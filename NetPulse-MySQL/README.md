# NetPulse - MySQL

This standalone FastAPI exercise stores devices and alerts in MySQL and uses
Alembic to manage schema changes. It does not contact actual network devices.

## Setup and run

From this directory, create a virtual environment and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Start MySQL, create a database and dedicated user with table-management
permissions, and update the MySQL settings in `.env`. Alternatively set
`DATABASE_URL` to a `mysql+pymysql://...` URL; it overrides individual
settings. Environment variables override `.env`. Never commit credentials.
Set `STORAGE_BACKEND=memory` for temporary in-memory storage.

```bash
alembic upgrade head
alembic current
alembic history
alembic check
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs. The first Alembic revision creates the devices
and alerts tables; the second adds optional `location`. To test the second
revision on a disposable database, run `alembic downgrade -1` and then
`alembic upgrade head`. Downgrading deletes the location column and its data.
For future changes, run `alembic revision --autogenerate -m "description"` and
review the generated migration before applying it.

## Verify

Swagger exposes `POST /devices`, `GET /devices`, `GET /devices/{device_id}`,
`PATCH /devices/{device_id}/status`, `GET /alerts`, and `GET /health`. Register
the example router, update its status to offline twice, and check that one
alert is recorded. Duplicate IDs return 409 and missing IDs return 404. Restart
the server to check that MySQL retains the data. Use a new device ID if one
already exists.

```bash
python -m pytest -q
MYSQL_DB=netpulse_test alembic upgrade head
NETPULSE_TEST_MYSQL_DB=netpulse_test python -m pytest -q
```

Real MySQL tests are skipped unless a separate test database is configured.
Create it and grant the configured user access first. Do not set `DATABASE_URL`
for these commands because it overrides `MYSQL_DB`. Tests clean up only their
own uniquely named device and alert rows and refuse to use the application DB.

Routes handle HTTP, the service enforces business rules, the repository handles
storage, and the event module records alerts. Alembic manages the relational
schema. FastAPI generates `/openapi.json` from its routes and models.
