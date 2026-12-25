import logging
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.config.settings import settings

logger = logging.getLogger(__name__)

_pool = None


def connection_info():
    """Keyword arguments for psycopg.connect, built from settings."""
    return {
        "host": settings.db_host,
        "port": settings.db_port,
        "dbname": settings.db_name,
        "user": settings.db_user,
        "password": settings.db_password,
    }


def get_connection():
    """Open one new connection. Rows come back as dicts."""
    return psycopg.connect(**connection_info(), row_factory=dict_row)


def open_pool(min_size=1, max_size=5):
    """Create the shared connection pool. Call once at startup."""
    global _pool
    if _pool is None:
        _pool = ConnectionPool(
            kwargs={**connection_info(), "row_factory": dict_row},
            min_size=min_size,
            max_size=max_size,
            open=True,
        )
        logger.info("Connection pool opened (min=%s, max=%s)", min_size, max_size)
    return _pool


def close_pool():
    """Close every pooled connection. Call once at shutdown."""
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None
        logger.info("Connection pool closed")


@contextmanager
def get_transaction():
    """Borrow a connection, give a cursor; commit on success, roll back on any error."""
    if _pool is None:
        raise RuntimeError("Connection pool is not open. Call open_pool() first.")
    with _pool.connection() as conn:
        cur = conn.cursor()
        try:
            yield cur
            conn.commit()
        except Exception:
            conn.rollback()
            logger.warning("Transaction rolled back")
            raise
        finally:
            cur.close()


def check_database(timeout=2):
    """True if the database answers SELECT 1 within `timeout` seconds."""
    if _pool is None:
        return False
    try:
        with _pool.connection(timeout=timeout) as conn:
            conn.execute("SELECT 1")
        return True
    except Exception as e:
        logger.warning("Health check: database is down (%s)", e)
        return False