"""Serves the Home page to the browser window on this machine, and nobody else.

Streaming sites run in browsers on the same machine and could reach this address
too. So every request that reads or does anything needs a secret made at start-up.
"""

import hmac
import json
import mimetypes
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

WEB = Path(__file__).parent / "web"
FILES = {f"/{p.relative_to(WEB).as_posix()}": p for p in WEB.rglob("*") if p.is_file()}
FILES["/"] = WEB / "index.html"


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, controller, actions):
        super().__init__(("127.0.0.1", 0), Handler)
        self.controller = controller
        self.actions = actions
        self.token = secrets.token_urlsafe(32)
        self.host = f"127.0.0.1:{self.server_port}"
        self.url = f"http://{self.host}/?t={self.token}"


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if not self._right_host():
            return
        path = urlsplit(self.path).path
        if path in FILES:
            self._file(FILES[path])
        elif not self._allowed():
            return
        elif path == "/events":
            self._events()
        elif path.startswith("/image/"):
            services = self.server.controller.settings.services
            image = next((s.icon for s in services if s.id == path[7:] and s.icon.startswith("/")), None)
            self._file(Path(image)) if image else self._reply(404)
        else:
            self._reply(404)

    def do_POST(self):
        if not self._right_host() or not self._allowed():
            return
        name, _, argument = urlsplit(self.path).path.strip("/").partition("/")
        action = self.server.actions.get(name)
        if action is None:
            return self._reply(404)
        action(argument)
        self._reply(204)

    def _right_host(self):
        # refuses other names that have been pointed at this address
        if self.headers.get("Host") == self.server.host:
            return True
        self._reply(403)
        return False

    def _allowed(self):
        given = parse_qs(urlsplit(self.path).query).get("t", [""])[0]
        if hmac.compare_digest(given.encode(), self.server.token.encode()):
            return True
        self._reply(403)
        return False

    def _reply(self, status, body=b"", kind="text/plain"):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(body)

    def _file(self, path):
        try:
            body = path.read_bytes()
        except OSError:
            return self._reply(404)
        self._reply(200, body, mimetypes.guess_type(path.name)[0] or "application/octet-stream")

    def _events(self):
        """Send the state now, and again every time it changes."""
        controller = self.server.controller
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        seen = None
        try:
            while True:
                with controller.changed:
                    if seen == controller.version:
                        controller.changed.wait(15)
                    state = controller.state() if seen != controller.version else None
                    seen = controller.version
                self.wfile.write(f"data: {json.dumps(state)}\n\n".encode() if state else b": still here\n\n")
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass
