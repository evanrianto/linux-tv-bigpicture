import tempfile
import threading
import unittest
from pathlib import Path

from linux_tv.__main__ import sway_config
from linux_tv.controller import Controller, auto_scale, has_loaded, key_name
from linux_tv.settings import Service

SETTINGS = """
browser = "sh"
[[service]]
name = "Alpha"
url = "https://alpha.test/"
[[service]]
name = "Beta"
url = "https://beta.test/"
[[service]]
name = "Music"
url = "https://music.test/"
on_home = "keep"
"""


class Proc:
    pids = iter(range(100, 10000))

    def __init__(self, argv):
        self.argv, self.pid, self.ended = argv, next(self.pids), threading.Event()

    def wait(self):
        self.ended.wait(5)


class Sway:
    def __init__(self):
        self.commands, self.screens = [], []

    def command(self, text):
        self.commands.append(text)

    def outputs(self):
        return self.screens


class Timer:
    made = []

    def __init__(self, seconds, action, args):
        self.seconds, self.action, self.args, self.live = seconds, action, args, True
        Timer.made.append(self)

    def start(self):
        pass

    def cancel(self):
        self.live = False


class ControllerTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / "settings.toml"
        self.file.write_text(SETTINGS)
        self.sway, self.started, self.stopped, self.paused = Sway(), [], [], []
        Timer.made = []

        def spawn(argv):
            self.started.append(Proc(argv))
            return self.started[-1]
        self.c = Controller(self.sway, self.file, spawn=spawn, stop=lambda proc, closing: self.stopped.append(proc),
                            pause=self.paused.append, owns=lambda pid, ancestor: pid == ancestor, timer=Timer)
        self.addCleanup(lambda: [p.ended.set() for p in self.started])

    def window(self, change, proc, title="Ready", number=1):
        self.c.on_event("window", {"change": change, "container": {"id": number, "pid": proc.pid, "name": title}})

    def show(self, name, number=1):
        self.c.open(name)
        self.window("new", self.started[-1], number=number)
        return self.started[-1]

    def go_home(self):
        self.c.on_event("workspace", {"change": "focus", "current": {"name": "home"}})
        for thread in threading.enumerate():
            if thread is not threading.current_thread() and not thread.name.endswith("(_watch)"):
                thread.join(1)

    def test_a_service_stays_hidden_until_its_page_has_loaded(self):
        self.c.open("alpha")
        proc = self.started[0]
        self.window("new", proc, title="alpha.test/")
        self.assertEqual(self.c.state()["opening"], "alpha")
        self.window("title", proc, title="Alpha: watch now")
        self.assertEqual((self.c.state()["opening"], self.c.state()["current"]), (None, "alpha"))
        self.assertIn("workspace service-alpha", self.sway.commands)

    def test_a_slow_page_is_shown_anyway(self):
        self.c.open("alpha")
        self.window("new", self.started[0], title="")
        timer = Timer.made[-1]
        timer.action(*timer.args)
        self.assertEqual(self.c.state()["current"], "alpha")

    def test_home_pauses_the_service_but_keeps_it(self):
        proc = self.show("alpha")
        self.go_home()
        self.assertEqual(self.paused, [proc.pid])
        self.assertTrue(self.c.state()["services"][0]["running"])
        self.assertEqual(self.stopped, [])

    def test_music_is_neither_paused_nor_closed(self):
        self.show("music")
        self.go_home()
        self.show("alpha", number=2)
        self.assertEqual((self.paused, self.stopped), ([], []))

    def test_opening_another_service_closes_the_first(self):
        first = self.show("alpha")
        self.go_home()
        self.show("beta", number=2)
        self.assertEqual(self.stopped, [first])
        self.assertIn("[con_id=1] kill", self.sway.commands)

    def test_a_window_that_appears_after_cancelling_is_closed(self):
        self.c.open("alpha")
        proc = self.started[-1]
        self.c.cancel()
        self.sway.commands.clear()
        self.c.on_event("window", {"change": "new", "container": {"id": 77, "pid": proc.pid, "name": ""}})
        self.assertEqual(self.sway.commands, ["[con_id=77] kill"])

    def test_reopening_waits_for_the_old_window_to_close(self):
        first = self.show("alpha")
        self.go_home()
        self.c.close("alpha")
        opening = threading.Thread(target=self.c.open, args=("alpha",))
        opening.start()
        opening.join(0.2)
        self.assertEqual(self.started, [first])
        first.ended.set()
        opening.join(2)
        self.assertEqual(len(self.started), 2)

    def test_going_home_while_waiting_means_it_does_not_open(self):
        first = self.show("alpha")
        self.go_home()
        self.c.close("alpha")
        opening = threading.Thread(target=self.c.open, args=("alpha",))
        opening.start()
        opening.join(0.2)
        self.c.on_event("binding", {"binding": {"command": "workspace home"}})
        first.ended.set()
        opening.join(2)
        self.assertEqual(self.started, [first])

    def test_going_back_to_an_open_service_does_not_start_it_again(self):
        self.show("alpha")
        self.go_home()
        self.c.open("alpha")
        self.assertEqual(len(self.started), 1)
        self.assertEqual(self.c.state()["current"], "alpha")

    def test_pressing_enter_twice_starts_one_service(self):
        self.c.open("alpha")
        self.c.open("alpha")
        self.assertEqual(len(self.started), 1)

    def test_the_home_key_cancels_an_opening_service(self):
        self.c.open("alpha")
        self.c.on_event("binding", {"binding": {"command": "workspace home"}})
        self.assertEqual(self.stopped, self.started)
        self.window("new", self.started[0])
        self.assertIsNone(self.c.state()["current"])
        self.assertFalse([t for t in Timer.made if t.live])

    def test_other_keys_do_not_cancel(self):
        self.c.open("alpha")
        self.c.on_event("binding", {"binding": {"command": "exec wpctl"}})
        self.assertEqual(self.c.state()["opening"], "alpha")

    def test_a_service_that_never_appears_gives_a_message(self):
        self.c.open("alpha")
        timer = Timer.made[0]
        timer.action(*timer.args)
        self.assertEqual(self.stopped, self.started)
        self.assertIn("Alpha didn't open", self.c.state()["message"])

    def test_a_missing_browser_gives_a_message(self):
        self.file.write_text(SETTINGS.replace('"sh"', '"no-such-browser"'))
        self.c.reload()
        self.c.open("alpha")
        self.assertIn("Alpha didn't open", self.c.state()["message"])
        self.assertEqual(self.c.state()["opening"], None)

    def test_closing_the_last_window_returns_home(self):
        proc = self.show("alpha")
        self.window("new", proc, number=2)
        self.window("close", proc, number=2)
        self.assertEqual(self.c.state()["current"], "alpha")
        self.window("close", proc, number=1)
        self.assertIsNone(self.c.state()["current"])
        self.assertEqual(self.sway.commands[-1], "workspace home")

    def test_a_mistake_in_the_settings_keeps_the_last_good_ones(self):
        self.show("alpha")
        self.file.write_text("text_size = 'big'")
        self.go_home()
        state = self.c.state()
        self.assertEqual(len(state["services"]), 3)
        self.assertIn("text_size", state["settings_error"])
        self.file.write_text(SETTINGS)
        self.c.reload()
        self.assertEqual(self.c.state()["settings_error"], "")

    def test_the_scale_follows_the_screen(self):
        self.sway.screens = [
            {"name": "HDMI-A-1", "active": True, "scale": 1.0, "current_mode": {"height": 2160}},
            {"name": "DP-1", "active": True, "scale": 1.0, "current_mode": {"height": 1080}},
            {"name": "DP-2", "active": False}]
        self.c.apply_scale()
        self.assertEqual(self.sway.commands, ['output "HDMI-A-1" scale 2.0'])


class HelpersTest(unittest.TestCase):
    def test_auto_scale(self):
        self.assertEqual([auto_scale(h) for h in (720, 1080, 1440, 2160)], [1.0, 1.0, 1.5, 2.0])

    def test_has_loaded(self):
        site = Service(id="a", name="A", url="https://www.a.test/home")
        for title in ("", None, "www.a.test/home", "https://www.a.test/", "Untitled"):
            self.assertFalse(has_loaded(site, title), title)
        self.assertTrue(has_loaded(site, "A Home"))

    def test_key_names(self):
        self.assertEqual(key_name("Super_L"), "the Windows key")
        self.assertEqual(key_name("F12"), "F12")

    def test_home_keys_reach_the_window_manager(self):
        config = sway_config(("Super_L", "F12"), "daemon")
        self.assertIn("bindsym --inhibited --release Super_L workspace home\n", config)
        self.assertIn("bindsym --inhibited F12 workspace home\n", config)


if __name__ == "__main__":
    unittest.main()
