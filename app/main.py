"""Application entry point.

Run it from the project root:
    python -m app.main

Starts the HTTP server on the host/port from .env (default http://127.0.0.1:8000).
Stop it with Ctrl+C.
"""
import logging
from http.server import ThreadingHTTPServer

from app import APP_NAME, __version__
from app.config.settings import settings
from app.core.handler import make_handler
from app.core.router import Router
from app.database.connection import close_pool, open_pool
from app.routes import (category_routes, expense_routes, health_routes, income_routes,
                        report_routes, user_routes)
from app.utils.logger import setup_logging

logger = logging.getLogger(__name__)


def build_router():
    router = Router()
    router.include(health_routes.group)
    router.include(user_routes.group)
    router.include(category_routes.group)
    router.include(expense_routes.group)
    router.include(income_routes.group)
    router.include(report_routes.group)
    return router


def main():
    setup_logging()
    open_pool()
    server = ThreadingHTTPServer((settings.host, settings.port), make_handler(build_router()))
    logger.info("%s v%s listening on http://%s:%s", APP_NAME, __version__, settings.host, settings.port)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logger.info("Shutting down")
    finally:
        server.server_close()
        close_pool()


if __name__ == "__main__":
    main()
