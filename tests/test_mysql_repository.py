import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete

from app.config import get_settings
from app.db.models import AlertRow, DeviceRow
from app.db.session import create_database_engine, create_session_factory
from app.exceptions import DeviceAlreadyExistsError, DeviceNotFoundError
from app.main import app
from app.models import DeviceCreate
from app.repositories.mysql_device_repository import MySqlDeviceRepository
from app.services.device_service import DeviceService


@pytest.fixture
def mysql_repository(monkeypatch):
    test_db = os.getenv("NETPULSE_TEST_MYSQL_DB")
    if not test_db:
        pytest.skip("Set NETPULSE_TEST_MYSQL_DB to a dedicated migrated test database")
    settings = get_settings()
    if settings.database_url:
        pytest.fail("Unset DATABASE_URL when running tests with NETPULSE_TEST_MYSQL_DB")
    if test_db == settings.mysql_db:
        pytest.fail("The MySQL test database must differ from the application database")
    monkeypatch.setenv("MYSQL_DB", test_db)
    monkeypatch.setenv("STORAGE_BACKEND", "mysql")
    engine = create_database_engine(get_settings())
    sessions = create_session_factory(engine)
    device_id = f"test-{uuid4().hex}"
    try:
        yield MySqlDeviceRepository(sessions), device_id
    finally:
        with sessions.begin() as session:
            session.execute(delete(AlertRow).where(AlertRow.device_id == device_id))
            session.execute(delete(DeviceRow).where(DeviceRow.device_id == device_id))
        engine.dispose()


def test_mysql_service_rules_and_repository(mysql_repository):
    repository, device_id = mysql_repository
    service = DeviceService(repository)
    device = DeviceCreate(
        device_id=device_id, name="Test Router", device_type="router",
        ip_address="192.168.10.1", status="offline", location="Lab",
    )
    assert service.register(device).location == "Lab"
    assert not [a for a in service.list_alerts() if a.device_id == device_id]
    with pytest.raises(DeviceAlreadyExistsError):
        repository.add_device(device)
    with pytest.raises(DeviceAlreadyExistsError):
        service.register(device)
    with pytest.raises(DeviceNotFoundError):
        service.get("missing-" + device_id)
    with pytest.raises(DeviceNotFoundError):
        service.update_status("missing-" + device_id, "offline")
    service.update_status(device_id, "online")
    service.update_status(device_id, "offline")
    service.update_status(device_id, "offline")
    alerts = [a for a in service.list_alerts() if a.device_id == device_id]
    assert len(alerts) == 1
    assert alerts[0].timestamp.utcoffset().total_seconds() == 0
    assert service.get(device_id).status == "offline"
    assert any(d.device_id == device_id for d in service.list())


def test_mysql_api_persistence_across_app_restart(mysql_repository):
    _, device_id = mysql_repository
    payload = {
        "device_id": device_id, "name": "Test Router", "device_type": "router",
        "ip_address": "192.168.10.1", "status": "online",
    }
    with TestClient(app) as client:
        assert client.post("/devices", json=payload).status_code == 201
        assert client.post("/devices", json=payload).status_code == 409
        assert client.patch(f"/devices/{device_id}/status", json={"status": "offline"}).status_code == 200
        assert client.patch(f"/devices/{device_id}/status", json={"status": "offline"}).status_code == 200
    with TestClient(app) as client:
        assert client.get(f"/devices/{device_id}").json()["status"] == "offline"
        alerts = [a for a in client.get("/alerts").json() if a["device_id"] == device_id]
        assert len(alerts) == 1
