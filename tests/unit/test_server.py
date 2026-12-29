import http.client
import json
import threading
import unittest

from linux_tv.server import Server


class FakeController:
    def __init__(self):
        self.changed, self.version = threading.Condition(threading.RLock()), 1
        self.settings = type("S", (), {"services": ()})

    def state(self):
        return {"version": self.version}


class ServerTest(unittest.TestCase):
    def setUp(self):
        self.opened = []
        self.server = Server(FakeController(), {"open": self.opened.append})
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def ask(self, method, path, host=None, token=True):
        connection = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
        self.addCleanup(connection.close)
        path += f"?t={self.server.token}" if token else ""
        connection.request(method, path, headers={"Host": host or self.server.host})
        return connection.getresponse()

    def test_home_and_its_files_load(self):
        for path in ("/", "/home.js", "/home.css", "/Archivo.ttf", "/icons/netflix.svg"):
            self.assertEqual(self.ask("GET", path, token=False).status, 200, path)

    def test_actions_need_the_secret(self):
        self.assertEqual(self.ask("POST", "/open/netflix", token=False).status, 403)
        self.assertEqual(self.ask("GET", "/events", token=False).status, 403)
        self.assertEqual(self.opened, [])
        self.assertEqual(self.ask("POST", "/open/netflix").status, 204)
        self.assertEqual(self.opened, ["netflix"])

    def test_other_host_names_are_refused(self):
        self.assertEqual(self.ask("GET", "/", host="evil.test").status, 403)
        self.assertEqual(self.ask("POST", "/open/netflix", host="evil.test").status, 403)
        self.assertEqual(self.opened, [])

    def test_reading_never_acts_and_unknown_paths_fail(self):
        self.assertEqual(self.ask("GET", "/open/netflix").status, 404)
        self.assertEqual(self.ask("POST", "/format/disk").status, 404)
        self.assertEqual(self.ask("GET", "/../settings.py").status, 404)
        self.assertEqual(self.ask("GET", "/image/netflix").status, 404)
        self.assertEqual(self.opened, [])

    def test_changes_are_sent_as_they_happen(self):
        response = self.ask("GET", "/events")
        self.assertEqual(json.loads(response.readline()[6:]), {"version": 1})
        response.readline()
        controller = self.server.controller
        with controller.changed:
            controller.version = 2
            controller.changed.notify_all()
        self.assertEqual(json.loads(response.readline()[6:]), {"version": 2})


if __name__ == "__main__":
    unittest.main()
