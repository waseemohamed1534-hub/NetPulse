from fastapi.testclient import TestClient
import pytest

from app.config import get_settings
from app.main import app


def test_api_contract_and_alerts(monkeypatch):
    monkeypatch.setenv("STORAGE_BACKEND", "memory")
    with TestClient(app) as client:
        schema = client.get("/openapi.json").json()
        operations = {(path, method) for path, methods in schema["paths"].items() for method in methods}
        assert operations == {
            ("/devices", "post"),
            ("/devices", "get"),
            ("/devices/{device_id}", "get"),
            ("/devices/{device_id}/status", "patch"),
            ("/alerts", "get"),
            ("/health", "get"),
        }
        assert "409" in schema["paths"]["/devices"]["post"]["responses"]
        assert "404" in schema["paths"]["/devices/{device_id}"]["get"]["responses"]
        assert "404" in schema["paths"]["/devices/{device_id}/status"]["patch"]["responses"]
        assert client.get("/health").json() == {"status": "ok"}
        device = {
            "device_id": "RTR-101",
            "name": "Branch Router",
            "device_type": "router",
            "ip_address": "192.168.10.1",
            "status": "online",
        }
        assert client.post("/devices", json=device).status_code == 201
        assert client.post("/devices", json=device).status_code == 409
        assert client.get("/devices/missing").status_code == 404
        assert client.patch("/devices/missing/status", json={"status": "offline"}).status_code == 404
        assert client.post("/devices", json={**device, "ip_address": "invalid"}).status_code == 422
        assert client.patch("/devices/RTR-101/status", json={"status": "offline"}).status_code == 200
        assert client.patch("/devices/RTR-101/status", json={"status": "offline"}).status_code == 200
        assert len(client.get("/alerts").json()) == 1


def test_invalid_backend_is_not_silently_ignored(monkeypatch):
    monkeypatch.setenv("STORAGE_BACKEND", "invalid")
    with pytest.raises(ValueError, match="STORAGE_BACKEND"):
        get_settings()
