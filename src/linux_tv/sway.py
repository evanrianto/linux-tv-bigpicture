"""Talks to the sway window manager over its socket. See sway-ipc(7)."""

import json
import os
import socket
import struct

MAGIC = b"i3-ipc"
RUN_COMMAND, SUBSCRIBE, GET_OUTPUTS, GET_TREE = 0, 2, 3, 4
EVENTS = {0x80000000: "workspace", 0x80000001: "output", 0x80000003: "window", 0x80000005: "binding"}


class SwayError(Exception):
    pass


class Connection:
    def __init__(self, path=None):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.connect(path or os.environ["SWAYSOCK"])

    def close(self):
        self.sock.close()

    def send(self, kind, payload=""):
        data = payload.encode()
        self.sock.sendall(MAGIC + struct.pack("=II", len(data), kind) + data)

    def receive(self):
        header = self._read(14)
        if header[:6] != MAGIC:
            raise SwayError("unexpected reply")
        length, kind = struct.unpack("=II", header[6:])
        return kind, json.loads(self._read(length))

    def _read(self, size):
        data = b""
        while len(data) < size:
            chunk = self.sock.recv(size - len(data))
            if not chunk:
                raise SwayError("sway has gone")
            data += chunk
        return data


class Sway:
    def _ask(self, kind, payload=""):
        # one short-lived connection per question, so threads never share one
        connection = Connection()
        try:
            connection.send(kind, payload)
            return connection.receive()[1]
        finally:
            connection.close()

    def command(self, text):
        return all(r.get("success") for r in self._ask(RUN_COMMAND, text))

    def outputs(self):
        return self._ask(GET_OUTPUTS)

    def windows(self):
        found, queue = [], [self._ask(GET_TREE)]
        while queue:
            node = queue.pop()
            if node.get("pid") and node.get("type") in ("con", "floating_con"):
                found.append(node)
            queue += node.get("nodes", []) + node.get("floating_nodes", [])
        return found

    def subscribe(self):
        """Start listening now, and return an iterator of (kind, event)."""
        # sway 1.7, in Debian 12, refuses the whole request because it has no output events
        for wanted in (list(EVENTS.values()), ["workspace", "window", "binding"]):
            connection = Connection()
            connection.send(SUBSCRIBE, json.dumps(wanted))
            if connection.receive()[1].get("success"):
                return self._events(connection)
            connection.close()
        raise SwayError("sway refused the subscription")

    @staticmethod
    def _events(connection):
        while True:
            kind, event = connection.receive()
            if kind in EVENTS:
                yield EVENTS[kind], event
