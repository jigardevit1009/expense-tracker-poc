"""GET /health: is the app running, and can it reach the database? (for monitoring tools)"""
from minihttp.response import Response
from minihttp.router import APIGroup

from app import APP_NAME, __version__
from app.database.connection import check_database

group = APIGroup("/health")


@group.get("")
def health(request):
    """200 when the database answers; 503 Service Unavailable when it doesn't."""
    db_ok = check_database()
    return Response(200 if db_ok else 503, {
        "status": "ok" if db_ok else "degraded",
        "app": APP_NAME,
        "version": __version__,
        "database": "up" if db_ok else "down",
    })
