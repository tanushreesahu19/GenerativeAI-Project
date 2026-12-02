# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Gym membership management app: a React (Vite, plain JSX) frontend in `frontend/` and a FastAPI + SQLModel + SQLite backend in `backend/`. Staff manage membership plans and members (add, edit, renew, delete, filter by status).

## Commands

Backend (run from `backend/`; on Windows the venv interpreter is `.venv/Scripts/python`):

```bash
python -m venv .venv && .venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python -m uvicorn app.main:app --reload --port 8000   # API at :8000, docs at /docs
.venv/Scripts/python -m pytest                                       # all tests
.venv/Scripts/python -m pytest tests/test_api.py::test_renew_expired_member_restarts_from_today  # single test
```

Frontend (run from `frontend/`):

```bash
npm install
npm run dev     # http://localhost:5173
npm run build   # production build into dist/
```

Run both servers for local development. There is no linter or frontend test setup.

## Architecture

- **API wiring:** Every backend route is under `/api`. The frontend uses relative `/api/...` URLs, and `frontend/vite.config.js` proxies those to `127.0.0.1:8000`. CORS in `backend/app/main.py` also allows `localhost:5173`. All HTTP calls go through `frontend/src/api.js`, which turns FastAPI `detail` errors into `Error` messages.
- **Models (`backend/app/models.py`):** Uses the SQLModel pattern of `*Base` → table model / `*Create` / `*Update` / `*Read`. `MemberRead` adds two derived fields, `status` and `plan_name`, that are not stored; `routers/members.py::to_read` computes them.
- **Membership dates:**
  - `end_date` is stored. It is computed from `start_date + plan.duration_months` using `add_months`, which clamps month-end days.
  - `status` (`active` / `expiring` within `EXPIRING_SOON_DAYS` / `expired`) is always computed from `end_date` at read time. Status filtering and `/members/stats` happen in Python, not SQL.
  - `POST /api/members/{id}/renew` extends an active membership from its current `end_date`, while an expired one restarts from today.
  - `PUT` recomputes `end_date` only if `plan_id` or `start_date` actually changes, so editing contact details keeps renewal extensions.
- **Database:** `init_db()` runs in the FastAPI lifespan. It creates the tables and seeds four default plans when the plan table is empty. The DB location comes from `GYM_DATABASE_URL` (default `sqlite:///./gym.db`, relative to the working directory). There are no migrations: schema changes need `gym.db` to be deleted, or a migration tool added.
- **Tests (`backend/tests/test_api.py`):** Tests override the `get_session` dependency with an in-memory SQLite `StaticPool` engine. They deliberately do *not* use `TestClient` as a context manager, so the lifespan, which would touch the real `gym.db`, never runs.
- **Frontend:** There is no router. `App.jsx` switches between `pages/MembersPage.jsx` and `pages/PlansPage.jsx` with tab state. `MemberForm` handles both create and edit; it is re-keyed by member id to reset its state.
