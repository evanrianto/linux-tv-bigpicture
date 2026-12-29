import argparse
import os
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

from . import __version__, browser, processes, settings
from .controller import GO_HOME, Controller

SWAY_CONFIG = """\
# Written by linux-tv each time the session starts. Edit settings.toml instead.
default_border none
default_floating_border none
focus_on_window_activation none
output * background #000000 solid_color
seat * hide_cursor 3000

# Web pages may ask to receive every key. Refuse, so the Home key always works.
seat * shortcuts_inhibitor disable

# New windows start out of sight. The launcher brings each one forward when it is ready.
assign [app_id=".*"] workspace waiting
assign [class=".*"] workspace waiting

{home_keys}

# Leaves the session even if the launcher is stuck.
bindsym --inhibited Ctrl+Mod1+Delete exit

bindsym --inhibited --locked XF86AudioRaiseVolume exec wpctl set-volume -l 1 @DEFAULT_AUDIO_SINK@ 5%+
bindsym --inhibited --locked XF86AudioLowerVolume exec wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%-
bindsym --inhibited --locked XF86AudioMute exec wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle
bindsym --inhibited --locked XF86AudioPlay exec playerctl play-pause

exec dbus-update-activation-environment --systemd WAYLAND_DISPLAY DISPLAY SWAYSOCK XDG_CURRENT_DESKTOP
exec {daemon}
"""

MODIFIERS = {"Super_L", "Super_R", "Alt_L", "Alt_R", "Control_L", "Control_R", "Shift_L", "Shift_R"}


def sway_config(home_keys, daemon):
    lines = []
    for key in home_keys:
        # a modifier only counts when pressed alone, which is known when it is let go
        release = "--release " if key in MODIFIERS else ""
        lines.append(f"bindsym --inhibited {release}{key} {GO_HOME}")
    return SWAY_CONFIG.format(home_keys="\n".join(lines), daemon=daemon)


def session():
    """Replace this process with sway, showing the launcher and nothing else."""
    try:
        chosen = settings.load(settings.ensure_config())
    except settings.SettingsError as e:
        print(e, file=sys.stderr)  # Home shows it too
        chosen = settings.load(settings.DEFAULT)
    runtime = Path(os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{os.getuid()}")
    config = runtime / "linux-tv-sway.conf"
    config.write_text(sway_config(chosen.home_keys, f"{sys.executable} -P -m linux_tv daemon"))
    root = str(Path(__file__).parent.parent)
    os.environ["PYTHONPATH"] = os.pathsep.join(filter(None, [root, os.environ.get("PYTHONPATH")]))
    os.environ["XDG_CURRENT_DESKTOP"] = "sway"
    argv = ["sway", "--config", str(config)]
    if Path("/proc/driver/nvidia/version").exists():
        argv.append("--unsupported-gpu")
    if shutil.which("systemd-cat") and Path("/run/systemd/system").exists():
        argv = ["systemd-cat", "--identifier=linux-tv", *argv]
    os.execvp(argv[0], argv)


def daemon():
    from .server import Server
    from .sway import Sway, SwayError

    sway = Sway()
    controller = Controller(sway, settings.ensure_config())
    for window in sway.windows():
        # left over from a launcher that crashed
        sway.command(f"[con_id={window['id']}] kill")

    def sleep(_):
        result = subprocess.run(["systemctl", "suspend"], capture_output=True, text=True)
        if result.returncode:
            print(result.stderr, file=sys.stderr)
            controller.say("This machine couldn't go to sleep.")

    def leave(_):
        controller.shut_down()
        sway.command("exit")

    server = Server(controller, {
        "open": controller.open,
        "close": controller.close,
        "cancel": lambda _: controller.cancel(),
        "reload": lambda _: controller.reload(),
        "sleep": sleep,
        "exit": leave,
    })
    threading.Thread(target=server.serve_forever, daemon=True).start()
    threading.Thread(target=keep_home_open, args=(controller, server.url), daemon=True).start()

    events = sway.subscribe()
    controller.apply_scale()
    try:
        for kind, event in events:
            try:
                controller.on_event(kind, event)
            except (KeyError, OSError) as e:
                print(f"ignored a {kind} event: {e!r}", file=sys.stderr)
    except (SwayError, OSError):
        controller.shut_down()


def keep_home_open(controller, url):
    while not controller.closing:
        path = browser.find(controller.settings.browser)
        if path:
            home = processes.start(browser.window(path, url, "home"))
            controller.home_pid = home.pid
            home.wait()
        else:
            print("No browser found. Install Google Chrome.", file=sys.stderr)
        time.sleep(1)


def run_daemon():
    """Restart the launcher if it ever crashes, so the viewer isn't left with a black screen."""
    while subprocess.run([sys.executable, "-P", "-m", "linux_tv", "daemon", "--once"]).returncode:
        time.sleep(1)


def check():
    """Report anything on this machine that would get in the way."""
    problems = 0

    def line(good, text, fix=""):
        nonlocal problems
        problems += not good
        print(("ok       " if good else "PROBLEM  ") + text + (f"\n         {fix}" if not good and fix else ""))

    path = settings.ensure_config()
    chosen = settings.load(settings.DEFAULT)
    try:
        chosen = settings.load(path)
        line(True, f"Settings: {path} ({len(chosen.services)} services)")
    except settings.SettingsError as e:
        line(False, f"Settings: {path}", str(e))
    found = browser.find(chosen.browser)
    line(browser.is_chrome(found), f"Browser: {found or 'none'}",
         "Most services need Google Chrome to play video. Get it from https://www.google.com/chrome/")
    for program, why in (("sway", "shows the launcher"), ("playerctl", "pauses services when you go Home"),
                         ("wpctl", "makes the volume keys work"), ("systemctl", "puts the machine to sleep")):
        line(shutil.which(program), f"{program}, which {why}", f"Install the package that provides {program}.")
    return 1 if problems else 0


def main():
    parser = argparse.ArgumentParser(prog="linux-tv", description="A sofa-friendly launcher for streaming services.")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("session", help="start the launcher on this screen (the login screen does this)")
    commands.add_parser("check", help="look for problems on this machine")
    inner = commands.add_parser("daemon", help="used by the session")
    inner.add_argument("--once", action="store_true")
    args = parser.parse_args()
    if args.command == "session":
        session()
    elif args.command == "check":
        sys.exit(check())
    elif args.once:
        daemon()
    else:
        run_daemon()


if __name__ == "__main__":
    main()
