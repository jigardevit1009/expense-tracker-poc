"""minihttp: a tiny web framework built on Python's standard library only.

It gives an app what Express gives a Node.js app:
    Request / Response   - read the request, build a JSON (or raw bytes) reply
    APIGroup / Router    - @group.get("/{id:int}") style routing, 404 / 405 handling
    make_handler()       - plugs the router into http.server and turns errors into HTTP codes
    errors               - AppError and its subclasses (400, 401, 404, 405, 409, 413)

Rule: this package never imports from the app that uses it. Everything it needs
(router, body-size limit) is passed in, so any project can reuse it.
"""
from .errors import (AppError, ConflictError, MethodNotAllowedError, NotFoundError,
                     PayloadTooLargeError, UnauthorizedError, ValidationError)
from .handler import make_handler
from .request import Request
from .response import Response
from .router import APIGroup, Router

__all__ = [
    "APIGroup", "AppError", "ConflictError", "MethodNotAllowedError", "NotFoundError",
    "PayloadTooLargeError", "Request", "Response", "Router", "UnauthorizedError",
    "ValidationError", "make_handler",
]
