# Gym Membership Manager

React (Vite) frontend + FastAPI backend for managing gym members and membership plans.

## Features

- Membership plans (name, duration in months, price); four default plans are seeded
- Members: add, edit, delete, search, filter by status
- Automatic end-date calculation and status (active / expiring in 7 days / expired)
- One-click renewal and a dashboard with member counts

## Running locally

Backend:

```bash
cd backend
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt   # macOS/Linux: .venv/bin/python
.venv/Scripts/python -m uvicorn app.main:app --reload --port 8000
```

Frontend (in a second terminal):

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. API docs are at http://localhost:8000/docs.

## Tests

```bash
cd backend
.venv/Scripts/python -m pytest
```
