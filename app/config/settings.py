"""App configuration, read from environment variables and the .env file.

Usage: `from app.config.settings import settings`, then `settings.db_host`, `settings.port`...
The password lives only in .env (git-ignored) and is never printed.
"""
import os
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"     # <project root>/.env


def load_env(path=ENV_FILE):
    """Read KEY=VALUE lines from a .env file into os.environ. Real env vars win (setdefault)."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue                                  # skip blanks, comments, bad lines
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


class Settings:
    """All configuration in one place, with safe defaults for local development."""

    def __init__(self):
        load_env()
        self.db_host = os.environ.get("DB_HOST", "localhost")
        self.db_port = int(os.environ.get("DB_PORT", "5432"))
        self.db_name = os.environ.get("DB_NAME", "expense_db")
        self.db_user = os.environ.get("DB_USER", "postgres")
        self.db_password = os.environ.get("DB_PASSWORD", "*****")
        self.host = os.environ.get("HOST", "127.0.0.1")
        self.port = int(os.environ.get("PORT", "8000"))
        self.log_level = os.environ.get("LOG_LEVEL", "INFO")

    def __repr__(self):
        """Readable summary for logs and debugging. The password is masked."""
        password = "***" if self.db_password else "(empty)"
        return (f"Settings(db={self.db_user}@{self.db_host}:{self.db_port}/{self.db_name}, "
                f"password={password})")


# One shared instance, created when this module is first imported.
settings = Settings()
