import json


class Response:
    """A JSON HTTP response."""

    def __init__(self, status=200, body=None, headers=None):
        self.status = status
        self.body = body
        self.headers = headers or {}

    def to_bytes(self):
        if self.body is None:
            return b""
        return json.dumps(self.body, ensure_ascii=False, default=str).encode("utf-8")

    def send(self, handler):
        payload = self.to_bytes()
        handler.send_response(self.status)
        handler.send_header("Content-Type", "application/json; charset=utf-8")
        handler.send_header("Content-Length", str(len(payload)))
        for name, value in self.headers.items():
            handler.send_header(name, value)
        handler.end_headers()
        handler.wfile.write(payload)