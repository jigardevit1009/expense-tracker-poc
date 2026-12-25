"""The incoming HTTP request, in an easy-to-use shape (like `req` in Express)."""
import json
from urllib.parse import parse_qs, urlsplit

from .errors import PayloadTooLargeError, ValidationError


class Request:
    """One HTTP request: method, path, query parameters, headers and raw body.

    `path_params` is filled in by the Router, e.g. {"id": 5} for /api/expenses/5.
    """

    def __init__(self, method, raw_path, headers, body=b""):
        parts = urlsplit(raw_path)                      # "/a?x=1" -> path "/a", query "x=1"
        self.method = method
        self.path = parts.path
        # parse_qs gives lists ({"page": ["2"]}); keep the first value of each key.
        self.query = {key: values[0] for key, values in parse_qs(parts.query).items()}
        self.headers = headers
        self.body = body
        self.path_params = {}

    @classmethod
    def from_handler(cls, handler, max_body_bytes=1_000_000):
        """Build a Request from http.server's handler. Rejects bodies over the limit (413)."""
        try:
            length = int(handler.headers.get("Content-Length") or 0)
        except ValueError:
            raise ValidationError("Invalid Content-Length header")
        if length > max_body_bytes:
            raise PayloadTooLargeError(f"Body is larger than {max_body_bytes} bytes")
        body = handler.rfile.read(length) if length > 0 else b""
        return cls(handler.command, handler.path, handler.headers, body)

    def json(self):
        """Parse the body as JSON. Empty or broken JSON -> 400 (never a crash)."""
        if not self.body:
            raise ValidationError("Request body is empty")
        try:
            return json.loads(self.body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ValidationError("Request body is not valid JSON")

    def get_int(self, name, default=None, minimum=None, maximum=None):
        """Read a query parameter as an int. Missing -> default. Not a number or out of range -> 400."""
        value = self.query.get(name)
        if value is None:
            return default
        try:
            number = int(value)
        except ValueError:
            raise ValidationError(f"Query parameter '{name}' must be a whole number")
        if minimum is not None and number < minimum:
            raise ValidationError(f"Query parameter '{name}' must be at least {minimum}")
        if maximum is not None and number > maximum:
            raise ValidationError(f"Query parameter '{name}' must be at most {maximum}")
        return number
