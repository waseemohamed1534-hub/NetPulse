# NetPulse

This repository contains two independent versions of the same network
monitoring exercise:

- [NetPulse-MongoDB](NetPulse-MongoDB/README.md): MongoDB collections and indexes.
- [NetPulse-MySQL](NetPulse-MySQL/README.md): MySQL tables and Alembic migrations.

Each directory has its own dependencies, configuration, application, and
tests. Follow that project's README and run its commands from its directory.
The databases are separate; data is not copied or synchronized between them.

## Frontend

`frontend/` is a React + Vite + TypeScript UI that works with either backend
(both expose the same API). Start one backend on port 8000, then:

```bash
cd frontend
cp .env.example .env   # VITE_API_BASE_URL=http://localhost:8000
npm install
npm run dev            # http://localhost:5173
```
