import os
from uuid import uuid4

import mongomock
import pytest
from fastapi.testclient import TestClient
from pymongo import MongoClient

from app.config import Settings
from app.db.collections import ensure_indexes
from app.exceptions import DeviceAlreadyExistsError, DeviceNotFoundError
from app.main import app
from app.models import DeviceCreate
from app.repositories.mongo_device_repository import MongoDeviceRepository
from app.services.device_service import DeviceService


@pytest.fixture(params=["mock", "mongodb"])
def mongo_db(request):
    uri = os.getenv("NETPULSE_TEST_MONGODB_URI")
    if request.param == "mongodb" and not uri:
        pytest.skip("Set NETPULSE_TEST_MONGODB_URI to run real MongoDB tests")
    client = (
        mongomock.MongoClient(tz_aware=True)
        if request.param == "mock"
        else MongoClient(uri, tz_aware=True, serverSelectionTimeoutMS=5000)
    )
    name = f"netpulse_test_{uuid4().hex}"
    settings = Settings("mongodb", uri or "mongodb://localhost:27017", name, "devices", "alerts")
    db = client[name]
    try:
        ensure_indexes(db, settings)
        yield db, settings
    finally:
        client.drop_database(name)
        client.close()


def device(device_id="RTR-101", status="online", **extra):
    return DeviceCreate(
        device_id=device_id,
        name="Branch Router",
        device_type="router",
        ip_address="192.168.10.1",
        status=status,
        **extra,
    )


def test_indexes_are_idempotent_and_unique(mongo_db):
    db, settings = mongo_db
    ensure_indexes(db, settings)
    assert set(db.list_collection_names()) >= {"devices", "alerts"}
    assert db.devices.index_information()["device_id_1"]["unique"] is True
    assert "device_id_1" in db.alerts.index_information()
    assert "timestamp_1" in db.alerts.index_information()
    repository = MongoDeviceRepository(db, settings)
    repository.add_device(device())
    with pytest.raises(DeviceAlreadyExistsError):
        repository.add_device(device())


def test_service_rules_and_repository_restart(mongo_db):
    db, settings = mongo_db
    service = DeviceService(MongoDeviceRepository(db, settings))
    service.register(device(status="offline"))
    assert service.list_alerts() == []
    with pytest.raises(DeviceAlreadyExistsError):
        service.register(device())
    with pytest.raises(DeviceNotFoundError):
        service.get("missing")
    with pytest.raises(DeviceNotFoundError):
        service.update_status("missing", "offline")
    service.update_status("RTR-101", "online")
    service.update_status("RTR-101", "offline")
    service.update_status("RTR-101", "offline")
    restarted = DeviceService(MongoDeviceRepository(db, settings))
    assert restarted.get("RTR-101").status == "offline"
    alerts = restarted.list_alerts()
    assert len(alerts) == 1
    assert alerts[0].device_id == "RTR-101"
    assert alerts[0].timestamp.utcoffset().total_seconds() == 0
    assert "_id" not in restarted.get("RTR-101").model_dump()
    assert "_id" not in alerts[0].model_dump()


def test_old_and_new_device_documents(mongo_db):
    db, settings = mongo_db
    db.devices.insert_one({
        "device_id": "OLD",
        "name": "Old router",
        "device_type": "router",
        "ip_address": "192.168.1.1",
        "status": "online",
    })
    repository = MongoDeviceRepository(db, settings)
    assert repository.get_device("OLD").location is None
    assert repository.add_device(device(location="London")).location == "London"
    assert repository.get_device("RTR-101").location == "London"


def test_real_mongodb_persists_across_application_restarts(monkeypatch):
    uri = os.getenv("NETPULSE_TEST_MONGODB_URI")
    if not uri:
        pytest.skip("Set NETPULSE_TEST_MONGODB_URI to run real MongoDB tests")
    client = MongoClient(uri, tz_aware=True, serverSelectionTimeoutMS=5000)
    name = f"netpulse_test_{uuid4().hex}"
    monkeypatch.setenv("STORAGE_BACKEND", "mongodb")
    monkeypatch.setenv("MONGODB_URI", uri)
    monkeypatch.setenv("MONGODB_DB_NAME", name)
    monkeypatch.setenv("DEVICES_COLLECTION", "devices")
    monkeypatch.setenv("ALERTS_COLLECTION", "alerts")
    payload = device().model_dump(mode="json")
    try:
        with TestClient(app) as api:
            assert api.post("/devices", json=payload).status_code == 201
            assert api.patch("/devices/RTR-101/status", json={"status": "offline"}).status_code == 200
            assert api.patch("/devices/RTR-101/status", json={"status": "offline"}).status_code == 200
        with TestClient(app) as api:
            assert api.get("/devices/RTR-101").json()["status"] == "offline"
            assert len(api.get("/alerts").json()) == 1
    finally:
        client.drop_database(name)
        client.close()
