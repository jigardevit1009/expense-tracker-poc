from app import APP_NAME, __version__
from app.core.response import Response
from app.core.router import APIGroup
from app.database.connection import check_database

group = APIGroup("/health")


@group.get("")
def health(request):
    db_ok = check_database()
    return Response(200 if db_ok else 503, {
        "status": "ok" if db_ok else "degraded",
        "app": APP_NAME,
        "version": __version__,
        "database": "up" if db_ok else "down",
    })
