import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


@dataclass(frozen=True)
class Settings:
    storage_backend: Literal["memory", "mysql"]
    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_db: str = "netpulse_db"
    mysql_user: str = "netpulse_user"
    mysql_password: str = ""
    database_url: str | None = None


def get_settings() -> Settings:
    backend = os.getenv("STORAGE_BACKEND", "memory")
    if backend not in ("memory", "mysql"):
        raise ValueError("STORAGE_BACKEND must be 'memory' or 'mysql'")

    settings = Settings(
        storage_backend=backend,
        mysql_host=os.getenv("MYSQL_HOST", "localhost"),
        mysql_port=int(os.getenv("MYSQL_PORT", "3306")),
        mysql_db=os.getenv("MYSQL_DB", "netpulse_db"),
        mysql_user=os.getenv("MYSQL_USER", "netpulse_user"),
        mysql_password=os.getenv("MYSQL_PASSWORD", ""),
        database_url=os.getenv("DATABASE_URL") or None,
    )
    return settings
