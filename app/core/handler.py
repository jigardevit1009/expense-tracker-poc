import logging
from http.server import BaseHTTPRequestHandler

from .errors import AppError
from .request import Request
from .response import Response

logger = logging.getLogger(__name__)


def make_handler(router, max_body_bytes=1_000_000):
    """Build a request handler class that sends every request through `router`."""

    class Handler(BaseHTTPRequestHandler):

        def do_GET(self):
            self._handle()

        def do_POST(self):
            self._handle()

        def do_PUT(self):
            self._handle()

        def do_PATCH(self):
            self._handle()

        def do_DELETE(self):
            self._handle()

        def _handle(self):
            try:
                request = Request.from_handler(self, max_body_bytes)
                route_func = router.resolve(request)
                response = route_func(request)
            except AppError as e:
                response = Response(e.status_code, e.to_dict(), e.headers)
            except Exception:
                logger.exception("Unhandled error on %s %s", self.command, self.path)
                response = Response(500, {"error": "internal_error", "message": "Something went wrong"})
            response.send(self)

        def log_message(self, format, *args):
            logger.info("%s - %s", self.address_string(), format % args)

    return Handler