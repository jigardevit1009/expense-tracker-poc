"""Application entry point.

Run it from the project root:
    python -m app.main

Starts the HTTP server on http://127.0.0.1:8000 (stop it with Ctrl+C).
"""
import logging
from http.server import ThreadingHTTPServer
from app.database.connection import close_pool, open_pool

from app import APP_NAME, __version__
from app.core.handler import make_handler
from app.core.router import Router
from app.routes import hello_routes
from app.routes import expense_routes
from app.utils.logger import setup_logging

logger = logging.getLogger(__name__)

HOST = "127.0.0.1"
PORT = 8000


def build_router():
    router = Router()
    router.include(hello_routes.group)
    router.include(expense_routes.group)
    return router


def main():
    setup_logging()
    open_pool()
    server = ThreadingHTTPServer((HOST, PORT), make_handler(build_router()))
    logger.info("%s v%s listening on http://%s:%s", APP_NAME, __version__, HOST, PORT)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logger.info("Shutting down")
    finally:
        server.server_close()
        close_pool()


if __name__ == "__main__":
    main()
