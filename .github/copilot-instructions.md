# Project Architecture & Coding Standards

## Stack
- Backends: two independent FastAPI apps with identical APIs, `NetPulse-MongoDB/` and `NetPulse-MySQL/` (each runs on `http://localhost:8000`; run one at a time).
- Frontend: React + Vite + TypeScript in `/frontend` (runs on `http://localhost:5173`).

## Frontend Conventions
- Keep all API calls centralized in `frontend/src/api/` using `import.meta.env.VITE_API_BASE_URL`.
- Match request and response payloads strictly to the Pydantic schemas in `NetPulse-*/app/models.py`.
- Use functional components, React hooks, and explicit loading/error states for every API call.
- Never hardcode `http://localhost:8000` inside UI components.
- Never commit `.env` files; always update `.env.example` when adding environment variables.
