# NetPulse - MongoDB

This standalone FastAPI exercise stores devices and alerts in MongoDB. It does
not contact actual network devices.

## Setup and run

From this directory, create a virtual environment and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Start a MongoDB server and edit `.env` if needed. The example uses
`mongodb://localhost:27017` and `netpulse_db`. Do not commit `.env` or share
connection strings containing credentials. Environment variables override
`.env`. Set `STORAGE_BACKEND=memory` to use temporary in-memory storage instead.
With MongoDB selected, startup fails explicitly if the database is unavailable.

```bash
python -m app.db.init_indexes
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs. Startup and the initialization command
idempotently create the unique device ID index and alert device ID/timestamp
indexes; the initialization command prints the collection and index details.
The user must have permission to create indexes, and existing duplicate device
IDs must be resolved before index creation.

## Verify

Swagger exposes `POST /devices`, `GET /devices`, `GET /devices/{device_id}`,
`PATCH /devices/{device_id}/status`, `GET /alerts`, and `GET /health`. Register
the example router, update its status to offline twice, and check that one
alert is recorded. Duplicate IDs return 409 and missing IDs return 404. Restart
the server to check that MongoDB retains the data. Use a new device ID if one
already exists.

```bash
python -m pytest -q
NETPULSE_TEST_MONGODB_URI='mongodb://localhost:27017' python -m pytest -q
```

Real MongoDB tests are skipped unless the test URI is set. They create uniquely
named test databases and drop only those databases; the test user must have
the necessary permissions.

Routes handle HTTP, the service enforces business rules, the repository handles
storage, and the event module records alerts. Optional `location` demonstrates
backward-compatible document evolution: older records read it as `null`.
FastAPI generates `/openapi.json` from its route and model definitions.
