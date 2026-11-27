from typing import Any

from pymongo import MongoClient
from pymongo.database import Database

from app.config import Settings


def create_client(settings: Settings) -> MongoClient[dict[str, Any]]:
    return MongoClient(settings.mongodb_uri, tz_aware=True, serverSelectionTimeoutMS=5000)


def get_db(client: MongoClient[dict[str, Any]], settings: Settings) -> Database[dict[str, Any]]:
    return client[settings.mongodb_db_name]
