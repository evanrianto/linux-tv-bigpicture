"""Shows Home in an ordinary browser, on any computer. Services open only for pretend.

Run: PYTHONPATH=src python3 tests/preview.py    then open the address it prints.
"""
import threading

from linux_tv import settings
from linux_tv.controller import Controller
from linux_tv.server import Server


class Pretend:
    pid = 0

    def __init__(self, argv):
        self.argv = argv

    def wait(self):
        threading.Event().wait()


class NoSway:
    def command(self, text):
        print("sway:", text, flush=True)


def show_soon(service_id):
    controller.open(service_id)
    if controller.opening:
        threading.Timer(1, lambda: controller._show(controller.opening)).start()


def home(_):
    controller.on_event("binding", {"binding": {"command": "workspace home"}})
    controller.on_event("workspace", {"change": "focus", "current": {"name": "home"}})


controller = Controller(NoSway(), settings.DEFAULT, spawn=Pretend, stop=lambda proc, closing: None, pause=lambda pid: None)
controller._argv = lambda service: [service.name]
server = Server(controller, {"open": show_soon, "close": controller.close, "cancel": home, "reload": lambda _: controller.reload(),
                             "sleep": lambda _: controller.say("This machine couldn't go to sleep."), "exit": print})
print(server.url, flush=True)
server.serve_forever()
