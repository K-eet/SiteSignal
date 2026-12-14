"""Role-scoped audit and release interface for a dedicated Linux service UID."""

import json
import os
import socket
import socketserver
import struct


OPERATIONS = {
    "trace_reviewer": {"view", "proposal", "freeze"},
    "label_custodian": {"grant"},
}
MAX_REQUEST = 1024 * 1024


class Broker:
    def __init__(self, seal, accounts):
        if set(accounts) != set(OPERATIONS) or len(set(accounts.values())) != len(accounts):
            raise ValueError("each broker role needs a distinct OS principal")
        if any(type(uid) is not int or uid <= 0 or uid == os.geteuid() for uid in accounts.values()):
            raise ValueError("broker roles must not be root or the service principal")
        self.roles = {uid: role for role, uid in accounts.items()}
        self.seal = seal

    def dispatch(self, uid, operation, args):
        if operation not in OPERATIONS.get(self.roles.get(uid), set()):
            raise PermissionError("operation denied")
        if operation == "freeze":
            return self.seal.freeze(*args)
        if operation == "view":
            return self.seal.view(*args)
        if operation == "proposal":
            return self.seal.proposal(*args)
        return self.seal.grant(*args)


class BrokerHandler(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(10)
        credentials = self.request.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i"))
        _, uid, _ = struct.unpack("3i", credentials)
        try:
            raw = self.rfile.readline(MAX_REQUEST + 1)
            if len(raw) > MAX_REQUEST:
                raise ValueError("oversized request")
            request = json.loads(raw)
            if set(request) != {"operation", "args"} or not isinstance(request["args"], list):
                raise ValueError("invalid request")
            response = {"ok": True, "result": self.server.broker.dispatch(uid, **request)}
        except (PermissionError, ValueError, TypeError, OSError):
            response = {"ok": False}
        self.wfile.write(json.dumps(response).encode() + b"\n")


class BrokerServer(socketserver.UnixStreamServer):
    """Run under a dedicated service UID; configure socket directory ACLs separately."""

    def __init__(self, path, broker):
        self.broker = broker
        super().__init__(path, BrokerHandler)
        os.chmod(path, 0o660)
