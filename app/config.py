import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


@dataclass(frozen=True)
class Settings:
    storage_backend: Literal["memory", "mongodb", "mysql"]
    mongodb_uri: str
    mongodb_db_name: str
    devices_collection: str
    alerts_collection: str
    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_db: str = "netpulse_db"
    mysql_user: str = "netpulse_user"
    mysql_password: str = ""
    database_url: str | None = None


def get_settings() -> Settings:
    backend = os.getenv("STORAGE_BACKEND", "memory")
    if backend not in ("memory", "mongodb", "mysql"):
        raise ValueError("STORAGE_BACKEND must be 'memory', 'mongodb', or 'mysql'")

    settings = Settings(
        storage_backend=backend,
        mongodb_uri=os.getenv("MONGODB_URI", "mongodb://localhost:27017"),
        mongodb_db_name=os.getenv("MONGODB_DB_NAME", "netpulse_db"),
        devices_collection=os.getenv("DEVICES_COLLECTION", "devices"),
        alerts_collection=os.getenv("ALERTS_COLLECTION", "alerts"),
        mysql_host=os.getenv("MYSQL_HOST", "localhost"),
        mysql_port=int(os.getenv("MYSQL_PORT", "3306")),
        mysql_db=os.getenv("MYSQL_DB", "netpulse_db"),
        mysql_user=os.getenv("MYSQL_USER", "netpulse_user"),
        mysql_password=os.getenv("MYSQL_PASSWORD", ""),
        database_url=os.getenv("DATABASE_URL") or None,
    )
    if not all(
        (
            settings.mongodb_uri,
            settings.mongodb_db_name,
            settings.devices_collection,
            settings.alerts_collection,
        )
    ):
        raise ValueError("MongoDB settings must not be empty")
    if settings.devices_collection == settings.alerts_collection:
        raise ValueError("Device and alert collections must be different")
    return settings
