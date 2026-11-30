from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.db.session import create_database_engine, create_session_factory
from app.repositories.device_repository import DeviceRepository, InMemoryDeviceRepository
from app.repositories.mysql_device_repository import MySqlDeviceRepository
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
        engine = create_database_engine(settings)
        try:
            with engine.connect() as connection:
                connection.exec_driver_sql("SELECT 1")
            app.state.device_service = DeviceService(
                MySqlDeviceRepository(create_session_factory(engine))
            )
            yield
        finally:
            engine.dispose()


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