"""Role-scoped fixture broker; it cannot release labels."""

import json
import os
import socket
import socketserver
import struct
from time import monotonic
from types import MappingProxyType


OPERATIONS = {
    "trace_reviewer": {"view", "proposal", "freeze"},
    "label_custodian": frozenset(),
}
MAX_REQUEST = 1024 * 1024
REQUEST_TIMEOUT = 10


def read_request(connection):
    """Read one JSON frame, terminated by a newline or write-side EOF."""
    deadline = monotonic() + REQUEST_TIMEOUT
    raw = bytearray()
    while len(raw) <= MAX_REQUEST:
        remaining = deadline - monotonic()
        if remaining <= 0:
            raise TimeoutError("request deadline exceeded")
        connection.settimeout(remaining)
        chunk = connection.recv(min(8192, MAX_REQUEST + 1 - len(raw)))
        line, delimiter, _ = chunk.partition(b"\n")
        raw.extend(line)
        if len(raw) > MAX_REQUEST:
            break
        if delimiter:
            return raw
        if not chunk:
            return raw
    raise ValueError("oversized request")


class Broker:
    def __init__(self, seal, accounts):
        accounts = dict(accounts)
        if set(accounts) != set(OPERATIONS) or len(set(accounts.values())) != len(accounts):
            raise ValueError("each broker role needs a distinct OS principal")
        if any(type(uid) is not int or uid <= 0 or uid == os.geteuid() for uid in accounts.values()):
            raise ValueError("broker roles must not be root or the service principal")
        self._roles = MappingProxyType({uid: role for role, uid in accounts.items()})
        self.seal = seal

    def dispatch(self, uid, operation, args):
        if operation == "grant":
            raise PermissionError("fixture only: label release is disabled")
        if operation not in OPERATIONS.get(self._roles.get(uid), ()):
            raise PermissionError("operation denied")
        if operation == "freeze":
            return self.seal.freeze(*args)
        if operation == "view":
            return self.seal.view(*args)
        if operation == "proposal":
            return self.seal.proposal(*args)
        raise PermissionError("operation denied")


class BrokerHandler(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(REQUEST_TIMEOUT)
        credentials = self.request.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i"))
        _, uid, _ = struct.unpack("3i", credentials)
        try:
            request = json.loads(read_request(self.request))
            if set(request) != {"operation", "args"} or not isinstance(request["args"], list):
                raise ValueError("invalid request")
            if request["operation"] == "grant":
                raise PermissionError("fixture only: label release is disabled")
            response = {"ok": True, "result": self.server.broker.dispatch(uid, **request)}
        except (PermissionError, ValueError, TypeError, OSError):
            response = {"ok": False}
        try:
            self.request.settimeout(REQUEST_TIMEOUT)
            self.wfile.write(json.dumps(response).encode() + b"\n")
        except OSError:
            return


class BrokerServer(socketserver.UnixStreamServer):
    """Run under a dedicated service UID; configure socket directory ACLs separately."""

    def __init__(self, path, broker):
        self.broker = broker
        super().__init__(path, BrokerHandler)
        os.chmod(path, 0o660)
