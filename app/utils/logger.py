"""Logging setup: every log line goes to the console and to logs/app.log."""
import logging
from pathlib import Path

LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


def setup_logging(level="INFO", log_file="logs/app.log"):
    """Configure logging once for the whole app: console + file.

    Every module then just does `logger = logging.getLogger(__name__)`.
    Calling this twice does nothing (handlers are only added once).
    """
    root = logging.getLogger()
    if root.handlers:
        return

    Path(log_file).parent.mkdir(parents=True, exist_ok=True)
    formatter = logging.Formatter(LOG_FORMAT)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(formatter)

    root.setLevel(level)
    root.addHandler(console_handler)
    root.addHandler(file_handler)
