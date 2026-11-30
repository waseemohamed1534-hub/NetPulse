from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.db.collections import ensure_indexes
from app.db.mongo import create_client, get_db
from app.repositories.device_repository import DeviceRepository, InMemoryDeviceRepository
from app.repositories.mongo_device_repository import MongoDeviceRepository
from app.routes.devices import create_devices_router
from app.services.device_service import DeviceService


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    if settings.storage_backend == "memory":
        repository: DeviceRepository = InMemoryDeviceRepository()
        app.state.device_service = DeviceService(repository)
        yield
    else:
        client = create_client(settings)
        try:
            db = get_db(client, settings)
            ensure_indexes(db, settings)
            app.state.device_service = DeviceService(MongoDeviceRepository(db, settings))
            yield
        finally:
            client.close()


app = FastAPI(title="NetPulse Device Monitoring API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(create_devices_router())


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}