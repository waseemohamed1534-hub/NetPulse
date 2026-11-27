from typing import Any

from pymongo import ReturnDocument
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from app.config import Settings
from app.db.collections import (
    alert_document,
    alert_from_document,
    device_document,
    device_from_document,
)
from app.exceptions import DeviceAlreadyExistsError
from app.models import AlertResponse, DeviceCreate, DeviceResponse, DeviceStatus


class MongoDeviceRepository:
    def __init__(self, db: Database[dict[str, Any]], settings: Settings) -> None:
        self._devices = db[settings.devices_collection]
        self._alerts = db[settings.alerts_collection]

    def add_device(self, device: DeviceCreate) -> DeviceResponse:
        document = device_document(device)
        try:
            self._devices.insert_one(document)
        except DuplicateKeyError as error:
            raise DeviceAlreadyExistsError(device.device_id) from error
        return device_from_document(document)

    def list_devices(self) -> list[DeviceResponse]:
        return [device_from_document(doc) for doc in self._devices.find()]

    def get_device(self, device_id: str) -> DeviceResponse | None:
        document = self._devices.find_one({"device_id": device_id})
        return device_from_document(document) if document is not None else None

    def update_status(
        self, device_id: str, status: DeviceStatus
    ) -> DeviceResponse | None:
        document = self._devices.find_one_and_update(
            {"device_id": device_id},
            {"$set": {"status": status}},
            return_document=ReturnDocument.AFTER,
        )
        return device_from_document(document) if document is not None else None

    def save_alert(self, alert: AlertResponse) -> AlertResponse:
        document = alert_document(alert)
        self._alerts.insert_one(document)
        return alert_from_document(document)

    def list_alerts(self) -> list[AlertResponse]:
        return [alert_from_document(doc) for doc in self._alerts.find()]
