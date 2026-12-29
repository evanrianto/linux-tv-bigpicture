"""Decides what is on screen: Home, or one of the services.

Home sits on its own sway workspace for the whole session, and each service gets
another. Going Home is therefore only a workspace switch, which sway does itself
the moment the Home key is pressed. This class reacts to that and tidies up.
"""

import sys
import threading
from urllib.parse import urlsplit

from . import browser, processes, settings as config

OPEN_TIMEOUT = 25  # seconds to wait for a service's window
LOAD_TIMEOUT = 4   # seconds a window may stay hidden while its page loads

HOME = "home"
GO_HOME = f"workspace {HOME}"


class Running:
    def __init__(self, service, proc):
        self.service = service
        self.proc = proc
        self.windows = []

    @property
    def workspace(self):
        return f"service-{self.service.id}"


class Controller:
    def __init__(self, sway, config_file, spawn=processes.start, stop=processes.stop,
                 pause=processes.pause_players, owns=processes.belongs_to, timer=threading.Timer):
        self.sway, self.config_file = sway, config_file
        self._spawn, self._stop, self._pause, self._owns, self._timer = spawn, stop, pause, owns, timer
        self.changed = threading.Condition(threading.RLock())
        self.version = 0
        self.running = {}       # service id -> Running
        self.current = None     # the Running on screen, or None for Home
        self.opening = None     # the Running whose window isn't ready yet
        self.message = ""       # the last thing that went wrong
        self.settings_error = ""
        self.home_pid = None
        self.closing = False
        self._timers = []
        self._stopping = {}     # service id -> its program, until that has ended
        self._request = 0       # counts openings and cancellations, so a late one can tell it is stale
        self.settings = None
        self.reload()

    # what Home needs to know

    def state(self):
        with self.changed:
            keys = self.settings.home_keys
            path = browser.find(self.settings.browser)
            return {
                "version": self.version,
                "services": [{
                    "id": s.id, "name": s.name, "color": s.color, "text": s.text,
                    "icon": s.icon if not s.icon.startswith("/") else "",
                    "image": s.icon.startswith("/"),
                    "running": s.id in self.running and self.running[s.id] is not self.opening,
                } for s in self.settings.services],
                "opening": self.opening.service.id if self.opening else None,
                "current": self.current.service.id if self.current else None,
                "message": self.message,
                "settings_error": self.settings_error,
                "home_key": key_name(keys[0]),
                "text_size": self.settings.text_size,
                "no_chrome": not self.settings.browser and not browser.is_chrome(path),
            }

    def _push(self):
        self.version += 1
        self.changed.notify_all()

    def reload(self):
        with self.changed:
            try:
                self.settings, self.settings_error = config.load(self.config_file), ""
            except config.SettingsError as e:
                self.settings_error = str(e)
                self.settings = self.settings or config.load(config.DEFAULT)
            self._push()

    # what Home can ask for

    def open(self, service_id):
        with self.changed:
            self._request += 1
            request, old = self._request, self._stopping.get(service_id)
        if old:
            # a new browser would join one that is still closing, and vanish with it
            old.wait()
        with self.changed:
            if request != self._request:
                return False
            service = next((s for s in self.settings.services if s.id == service_id), None)
            if service is None or self.closing:
                return False
            if self.opening:
                if self.opening.service.id == service_id:
                    return True
                self._drop(self.opening)
            self.message = ""
            run = self.running.get(service_id)
            if run:
                self._show(run)
                return True
            for other in list(self.running.values()):
                if not other.service.keeps_playing:
                    self._drop(other)
            try:
                run = Running(service, self._spawn(self._argv(service)))
            except OSError as e:
                print(f"{service.name}: {e}", file=sys.stderr)
                self._fail(service)
                return True
            self.running[service_id] = self.opening = run
            self._after(OPEN_TIMEOUT, self._gave_up, run)
            threading.Thread(target=self._watch, args=(run,), daemon=True).start()
            self._push()
            return True

    def cancel(self):
        """Stop waiting for a service that is still opening."""
        with self.changed:
            self._request += 1
            if self.opening:
                self._drop(self.opening)
            self.message = ""
            self._push()

    def close(self, service_id):
        with self.changed:
            run = self.running.get(service_id)
            if run:
                self._drop(run)
                self._push()

    def say(self, message):
        with self.changed:
            self.message = message
            self._push()

    def shut_down(self):
        with self.changed:
            self.closing = True
            waits = [self._end(run) for run in self.running.values()]
        for thread in waits:
            if thread:
                thread.join(9)

    # what sway tells us

    def on_event(self, kind, event):
        with self.changed:
            if kind == "binding":
                if event["binding"]["command"].startswith(GO_HOME) and not self.current:
                    self.cancel()
            elif kind == "workspace" and event["change"] == "focus":
                if event["current"]["name"] == HOME:
                    self._home_shown()
            elif kind == "window":
                handler = {"new": self._window_new, "title": self._window_title,
                           "close": self._window_closed}.get(event["change"])
                if handler:
                    handler(event["container"])
            elif kind == "output":
                self.apply_scale()

    def _window_new(self, window):
        if any(self._owns(window["pid"], proc.pid) for proc in self._stopping.values()):
            # cancelled just before its window appeared
            self._on(window, "kill")
            return
        run = self._owner(window)
        if run is None:
            if self.home_pid and self._owns(window["pid"], self.home_pid):
                self._on(window, f"move container to workspace {HOME}, fullscreen enable")
                if not self.current:
                    self.sway.command(GO_HOME)
            else:
                # not something we started, such as a permission question: show it where the viewer is
                self._on(window, "move container to workspace current, focus")
            return
        if run.windows:
            # sway keeps drawing the old window if a second one takes over its full screen
            self.sway.command(f"[con_id={run.windows[-1]}] fullscreen disable")
        run.windows.append(window["id"])
        self._on(window, f"move container to workspace {run.workspace}, fullscreen enable")
        if run is self.opening:
            if len(run.windows) == 1:
                self._after(LOAD_TIMEOUT, self._show_if_opening, run)
            self._window_title(window)
        elif run is self.current:
            self._on(window, "focus")

    def _window_title(self, window):
        run = self.opening
        if run and window["id"] in run.windows and has_loaded(run.service, window.get("name")):
            self._show(run)

    def _window_closed(self, window):
        run = next((r for r in self.running.values() if window["id"] in r.windows), None)
        if run is None:
            return
        run.windows.remove(window["id"])
        if run.windows:
            self.sway.command(f"[con_id={run.windows[-1]}] fullscreen enable")
        elif run is not self.opening:
            # a program may show a splash window first, so only give up on one that was on screen
            self._drop(run)
            self._push()

    def _home_shown(self):
        run, self.current = self.current, None
        if run:
            if not run.service.keeps_playing:
                threading.Thread(target=self._pause, args=(run.proc.pid,), daemon=True).start()
            self.reload()

    def _owner(self, window):
        return next((r for r in self.running.values() if self._owns(window["pid"], r.proc.pid)), None)

    def _on(self, window, command):
        self.sway.command(f"[con_id={window['id']}] {command}")

    # moving between states

    def _show_if_opening(self, run):
        with self.changed:
            if run is self.opening:
                self._show(run)

    def _show(self, run):
        self._cancel_timers()
        self.opening, self.current = None, run
        self.sway.command(f"workspace {run.workspace}")
        self._push()

    def _drop(self, run):
        """Stop a service. If it was on screen, Home takes its place."""
        self.running.pop(run.service.id, None)
        if run is self.opening:
            self._cancel_timers()
            self.opening = None
        if run is self.current:
            self.current = None
            self.sway.command(GO_HOME)
        self._stopping[run.service.id] = run.proc
        self._end(run)

    def _end(self, run):
        for window in run.windows:
            self.sway.command(f"[con_id={window}] kill")
        return self._stop(run.proc, bool(run.windows))

    def _fail(self, service):
        self.message = f"{service.name} didn't open. Press Enter to try again."
        self._push()

    def _gave_up(self, run):
        with self.changed:
            if run is self.opening:
                self._drop(run)
                self._fail(run.service)

    def _watch(self, run):
        run.proc.wait()
        with self.changed:
            if self.running.get(run.service.id) is run and not self.closing:
                failed = run is self.opening
                self._drop(run)
                self._fail(run.service) if failed else self._push()
            if self._stopping.get(run.service.id) is run.proc:
                del self._stopping[run.service.id]

    def _argv(self, service):
        if service.command:
            return list(service.command)
        path = browser.find(self.settings.browser)
        if not path:
            raise OSError("no browser found")
        return browser.window(path, service.url, service.id, self.settings.browser_args)

    def _after(self, seconds, action, run):
        timer = self._timer(seconds, action, args=(run,))
        timer.daemon = True
        timer.start()
        self._timers.append(timer)

    def _cancel_timers(self):
        for timer in self._timers:
            timer.cancel()
        self._timers = []

    # the screen

    def apply_scale(self):
        for output in self.sway.outputs():
            if not output.get("active"):
                continue
            wanted = self.settings.scale
            if wanted == "auto":
                wanted = auto_scale(output["current_mode"]["height"])
            if abs(output["scale"] - wanted) > 0.01:
                self.sway.command(f'output "{output["name"]}" scale {wanted}')


def auto_scale(height):
    """Make every TV behave like a 1080p one, which is what websites expect."""
    return max(1.0, round(height / 1080 * 2) / 2)


def has_loaded(service, title):
    """A browser window is named after its address until the page has a title."""
    if service.command:
        return True
    title = (title or "").strip().lower()
    host = urlsplit(service.url).hostname or ""
    return bool(title) and title not in ("untitled", "about:blank") and not title.startswith((host, "http"))


def key_name(key):
    names = {"Super_L": "the Windows key", "Super_R": "the right Windows key", "XF86HomePage": "the Home button"}
    return names.get(key, key.removeprefix("XF86").replace("_", " "))
