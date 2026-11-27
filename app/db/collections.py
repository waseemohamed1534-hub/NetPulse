from typing import Any, Mapping

from pymongo import ASCENDING
from pymongo.database import Database

from app.config import Settings
from app.models import AlertResponse, DeviceCreate, DeviceResponse


def device_document(device: DeviceCreate) -> dict[str, Any]:
    return device.model_dump(mode="json")


def device_from_document(document: Mapping[str, Any]) -> DeviceResponse:
    return DeviceResponse.model_validate({k: v for k, v in document.items() if k != "_id"})


def alert_document(alert: AlertResponse) -> dict[str, Any]:
    return alert.model_dump()


def alert_from_document(document: Mapping[str, Any]) -> AlertResponse:
    return AlertResponse.model_validate({k: v for k, v in document.items() if k != "_id"})


def ensure_indexes(db: Database[dict[str, Any]], settings: Settings) -> None:
    db[settings.devices_collection].create_index([("device_id", ASCENDING)], unique=True)
    db[settings.alerts_collection].create_index([("device_id", ASCENDING)])
    db[settings.alerts_collection].create_index([("timestamp", ASCENDING)])
