"""Reusable decorators."""
import functools
import logging
import time

logger = logging.getLogger(__name__)


def log_execution_time(func):
    """Log how long the decorated function takes, e.g. "FileExpenseStore.create took 1.20 ms".

    Usage: put @log_execution_time on the line above a function.
    """

    @functools.wraps(func)          # keep the original name and docstring on the wrapper
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:                    # runs even if func raises, so the time is always logged
            elapsed_ms = (time.perf_counter() - start) * 1000
            logger.info("%s took %.2f ms", func.__qualname__, elapsed_ms)

    return wrapper
