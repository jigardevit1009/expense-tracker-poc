"""The outgoing HTTP response (like `res.status(201).json(...)` in Express)."""
import json


class Response:
    """A JSON HTTP response: status code, body and optional extra headers."""

    def __init__(self, status=200, body=None, headers=None):
        self.status = status
        self.body = body                 # dict / list, or None for an empty body (e.g. 204)
        self.headers = headers or {}

    def to_bytes(self):
        """Encode the body as UTF-8 JSON. default=str turns Decimal and date into strings."""
        if self.body is None:
            return b""
        return json.dumps(self.body, ensure_ascii=False, default=str).encode("utf-8")

    def send(self, handler):
        """Write status line, headers and body to the client through http.server's handler."""
        payload = self.to_bytes()
        handler.send_response(self.status)
        handler.send_header("Content-Type", "application/json; charset=utf-8")
        handler.send_header("Content-Length", str(len(payload)))
        for name, value in self.headers.items():
            handler.send_header(name, value)
        handler.end_headers()
        handler.wfile.write(payload)
