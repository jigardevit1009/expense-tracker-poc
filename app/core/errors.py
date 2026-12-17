class AppError(Exception):

    """Base class for every error our app raises on purpose."""

    status_code = 500
    error_code = "internal_error"

    def __init__(self, message, details = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}

    def to_dict(self):
        body = {"error":self.error_code,"message":self.message}
        if self.details :
            body["details"] = self.details
        return body

class ValidationError(AppError):

    status_code = 400
    error_code = "validation_error"

class NotFoundError(AppError):

    status_code = 404
    error_code = "not_found"

class ConflictError(AppError):

    status_code = 409
    error_code = "conflict"

class UnauthorizedError(AppError):

    status_code = 401
    error_code = "unauthorized"