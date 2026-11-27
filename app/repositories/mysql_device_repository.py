from datetime import timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.db.models import AlertRow, DeviceRow
from app.exceptions import DeviceAlreadyExistsError
from app.models import AlertResponse, DeviceCreate, DeviceResponse, DeviceStatus


def device_response(row: DeviceRow) -> DeviceResponse:
    return DeviceResponse(
        device_id=row.device_id, name=row.name, device_type=row.device_type,
        ip_address=row.ip_address, status=row.status, location=row.location,
    )


def alert_response(row: AlertRow) -> AlertResponse:
    return AlertResponse(
        device_id=row.device_id,
        message=row.message,
        timestamp=row.timestamp.replace(tzinfo=timezone.utc),
    )


class MySqlDeviceRepository:
    def __init__(self, sessions: sessionmaker[Session]) -> None:
        self._sessions = sessions

    def add_device(self, device: DeviceCreate) -> DeviceResponse:
        row = DeviceRow(**device.model_dump(mode="json"))
        try:
            with self._sessions.begin() as session:
                session.add(row)
                session.flush()
                result = device_response(row)
        except IntegrityError as error:
            if error.orig.args and error.orig.args[0] == 1062:
                raise DeviceAlreadyExistsError(device.device_id) from error
            raise
        return result

    def list_devices(self) -> list[DeviceResponse]:
        with self._sessions() as session:
            return [device_response(row) for row in session.scalars(select(DeviceRow))]

    def get_device(self, device_id: str) -> DeviceResponse | None:
        with self._sessions() as session:
            row = session.get(DeviceRow, device_id)
            return device_response(row) if row is not None else None

    def update_status(self, device_id: str, status: DeviceStatus) -> DeviceResponse | None:
        with self._sessions.begin() as session:
            row = session.get(DeviceRow, device_id)
            if row is None:
                return None
            row.status = status
            session.flush()
            return device_response(row)

    def save_alert(self, alert: AlertResponse) -> AlertResponse:
        timestamp = alert.timestamp.astimezone(timezone.utc).replace(tzinfo=None)
        with self._sessions.begin() as session:
            row = AlertRow(device_id=alert.device_id, message=alert.message, timestamp=timestamp)
            session.add(row)
            session.flush()
            return alert_response(row)

    def list_alerts(self) -> list[AlertResponse]:
        with self._sessions() as session:
            return [alert_response(row) for row in session.scalars(select(AlertRow).order_by(AlertRow.id))]
