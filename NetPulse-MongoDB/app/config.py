import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


@dataclass(frozen=True)
class Settings:
    storage_backend: Literal["memory", "mongodb"]
    mongodb_uri: str
    mongodb_db_name: str
    devices_collection: str
    alerts_collection: str


def get_settings() -> Settings:
    backend = os.getenv("STORAGE_BACKEND", "memory")
    if backend not in ("memory", "mongodb"):
        raise ValueError("STORAGE_BACKEND must be 'memory' or 'mongodb'")

    settings = Settings(
        storage_backend=backend,
        mongodb_uri=os.getenv("MONGODB_URI", "mongodb://localhost:27017"),
        mongodb_db_name=os.getenv("MONGODB_DB_NAME", "netpulse_db"),
        devices_collection=os.getenv("DEVICES_COLLECTION", "devices"),
        alerts_collection=os.getenv("ALERTS_COLLECTION", "alerts"),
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
