#!/usr/bin/env python3
"""Small HTTP MEC app used to exercise MEP service registration."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from datetime import datetime, timezone


class Handler(BaseHTTPRequestHandler):
    server_version = "MecHello/1.0"

    def _send(self, status, body, content_type="application/json; charset=utf-8"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False, indent=2)
        payload = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path == "/":
            return self._send(200, "MEC Hello App is running. Try /health or /api/hello.\n", "text/plain; charset=utf-8")
        if self.path == "/health":
            return self._send(200, {"status": "UP", "app": "mec-hello-app"})
        if self.path == "/api/hello":
            return self._send(200, {
                "message": "Hello from a MEC app",
                "app": "mec-hello-app",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            })
        return self._send(404, {"error": "not_found", "path": self.path})

    def do_POST(self):
        if self.path != "/api/echo":
            return self._send(404, {"error": "not_found", "path": self.path})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, json.JSONDecodeError):
            return self._send(400, {"error": "invalid_json"})
        return self._send(200, {"received": data, "app": "mec-hello-app"})

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args), flush=True)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8080), Handler)
    print("mec-hello-app listening on 0.0.0.0:8080", flush=True)
    server.serve_forever()
