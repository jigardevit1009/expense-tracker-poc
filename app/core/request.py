import json
from urllib.parse import parse_qs, urlsplit

from .errors import PayloadTooLargeError, ValidationError


class Request:
    """One HTTP request: method, path, query params, headers and raw body."""

    def __init__(self, method, raw_path, headers, body=b""):
        parts = urlsplit(raw_path)
        self.method = method
        self.path = parts.path
        self.query = {key: values[0] for key, values in parse_qs(parts.query).items()}
        self.headers = headers
        self.body = body
        self.path_params = {}

    @classmethod
    def from_handler(cls, handler, max_body_bytes=1_000_000):
        try:
            length = int(handler.headers.get("Content-Length") or 0)
        except ValueError:
            raise ValidationError("Invalid Content-Length header")
        if length > max_body_bytes:
            raise PayloadTooLargeError(f"Body is larger than {max_body_bytes} bytes")
        body = handler.rfile.read(length) if length > 0 else b""
        return cls(handler.command, handler.path, handler.headers, body)

    def json(self):
        if not self.body:
            raise ValidationError("Request body is empty")
        try:
            return json.loads(self.body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ValidationError("Request body is not valid JSON")

    def get_int(self, name, default=None, minimum=None, maximum=None):
        """Read a query parameter as an int. Missing -> default. Bad -> 400."""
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