"""Errors the app raises on purpose. Each class knows its HTTP status code.

The central handler (handler.py) catches any AppError and sends
{"error": <error_code>, "message": ..., "details": {...}} with the matching status.
Any other exception is a bug: it is logged and the client gets a plain 500.
"""


class AppError(Exception):
    """Base class for every error the app raises on purpose."""

    status_code = 500
    error_code = "internal_error"
    headers = None          # extra response headers, e.g. {"Allow": "GET, PUT"} for 405

    def __init__(self, message, details=None):
        super().__init__(message)
        self.message = message
        self.details = details or {}     # per-field messages, e.g. {"amount": "must be > 0"}

    def to_dict(self):
        """The JSON body sent to the client."""
        body = {"error": self.error_code, "message": self.message}
        if self.details:
            body["details"] = self.details
        return body


class ValidationError(AppError):
    """400: the client sent bad input (body, query parameter, header)."""

    status_code = 400
    error_code = "validation_error"


class UnauthorizedError(AppError):
    """401: the client is not logged in (reserved; the project has no login)."""

    status_code = 401
    error_code = "unauthorized"


class NotFoundError(AppError):
    """404: no record, or no route, for what was asked."""

    status_code = 404
    error_code = "not_found"


class MethodNotAllowedError(AppError):
    """405: the path exists, but not for this method. Lists the allowed methods."""

    status_code = 405
    error_code = "method_not_allowed"

    def __init__(self, allowed):
        super().__init__("Method not allowed", {"allowed": allowed})
        self.headers = {"Allow": ", ".join(allowed)}


class ConflictError(AppError):
    """409: the request clashes with existing data (duplicate, still in use)."""

    status_code = 409
    error_code = "conflict"


class PayloadTooLargeError(AppError):
    """413: the request body is bigger than the server accepts."""

    status_code = 413
    error_code = "payload_too_large"
