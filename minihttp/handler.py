"""Glue between http.server and the Router, with one central error handler."""
import logging
from http.server import BaseHTTPRequestHandler

from .errors import AppError
from .request import Request
from .response import Response

logger = logging.getLogger(__name__)


def make_handler(router, max_body_bytes=1_000_000):
    """Build a request handler class that sends every request through `router`.

    http.server needs a class, not an object, so the router is captured in a closure.
    Use it as: ThreadingHTTPServer((host, port), make_handler(router)).
    """

    class Handler(BaseHTTPRequestHandler):
        """http.server calls do_<METHOD>; all of them go through _handle()."""

        def do_GET(self):
            self._handle()

        def do_POST(self):
            self._handle()

        def do_PUT(self):
            self._handle()

        def do_PATCH(self):
            self._handle()       # no PATCH routes exist; the router answers 405 in JSON

        def do_DELETE(self):
            self._handle()

        def _handle(self):
            """Request -> route function -> Response. Errors become JSON error responses."""
            try:
                request = Request.from_handler(self, max_body_bytes)
                route_func = router.resolve(request)
                response = route_func(request)
            except AppError as e:
                # Expected errors (400/404/405/409/413): send their status and message.
                response = Response(e.status_code, e.to_dict(), e.headers)
            except Exception:
                # A bug: full traceback goes to the log, the client gets no internals.
                logger.exception("Unhandled error on %s %s", self.command, self.path)
                response = Response(500, {"error": "internal_error", "message": "Something went wrong"})
            response.send(self)

        def log_message(self, format, *args):
            """Send http.server's access log lines to our logger instead of stderr."""
            logger.info("%s - %s", self.address_string(), format % args)

    return Handler
