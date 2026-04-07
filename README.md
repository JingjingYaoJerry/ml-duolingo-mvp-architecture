# ML Path (Duolingo-style ML learning) — MVP

Modular FastAPI backend with PostgreSQL, optional Redis/RQ worker, JSON exercise contracts, and a Vite + React lesson player (MCQ + Python code with subprocess grading).

## Prerequisites

- Python 3.11+
- Node 20+
- Docker (for Postgres and optional Redis)

## Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Set `DATABASE_URL` if not using the default in `app/config.py` (matches `docker-compose.yml`).

```powershell
docker compose up -d
$env:DATABASE_URL = "postgresql://ml:ml@localhost:5432/mlduo"
alembic upgrade head
python -m app.seed
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## Frontend

```powershell
cd frontend
npm install
npm run dev
```

The dev server proxies `/api` to `http://127.0.0.1:8000` (see `frontend/vite.config.ts`). Open the app URL printed by Vite (typically `http://localhost:5173`), register once, then work through the demo lesson.

## Optional worker

The API grades submissions synchronously in MVP. To run an RQ worker (queue name `ml_grading`) after you add enqueue calls:

```powershell
cd backend
python worker_main.py
```

## Layout

- `docs/SCOPE.md` — platform, monetization, and execution decisions.
- `contracts/exercises/` — JSON Schema for `mcq` and `python_code` payloads.
- `backend/app/` — FastAPI app, SQLAlchemy models, graders, subprocess sandbox.
- `frontend/` — lesson player UI.
