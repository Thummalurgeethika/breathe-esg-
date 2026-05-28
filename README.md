# Enterprise ESG Emissions Ingestion & Audit Platform

Production-style ESG data platform that ingests messy emissions/activity data (SAP, utility portals, travel exports), normalizes to a common schema, runs validation/anomaly checks, and supports analyst review with a complete audit trail.

## Repo structure

- `backend/` Django + DRF API (PostgreSQL)
- `frontend/` React + Tailwind dashboard (Axios, Recharts, React Router)
- `samples/` realistic messy CSV exports for testing uploads
- `schema.sql` reference schema (Django manages actual DB via migrations)
- `docker-compose.yml` one-command deployment (Postgres + backend + frontend)

## Backend (Django)

### Setup

1. Install Python **3.12.x** (Python 3.13 often forces source builds for `numpy/pandas` on Windows and will fail without a C/C++ toolchain).
2. Create a Postgres DB and set `DATABASE_URL` (or use SQLite for a quick local run).
3. From `backend/`:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# `.env.example` defaults to SQLite in `%TEMP%` for local dev. If you want Postgres, edit `DATABASE_URL` in `.env`.
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 0.0.0.0:8000
```

### Key API routes

- `POST /api/upload/sap` (multipart: `company_id`, `file`)
- `POST /api/upload/utility` (multipart: `company_id`, `file`)
- `POST /api/upload/travel` (multipart: `company_id`, `file`)
- `GET /api/records?company_id=...`
- `GET /api/analytics?company_id=...`
- `GET /api/audit-logs?company_id=...`
- `PATCH /api/records/:id/approve` (locks on approve)
- `PATCH /api/records/:id/reject`
- `PATCH /api/records/:id/edit`
- `GET /api/companies` / `POST /api/companies`

Authentication: DRF Token (`Authorization: Token <token>`).

## Frontend (React)

From `frontend/`:

```powershell
npm install
copy .env.example .env
npm run dev
```

Open `http://localhost:5173`.

## Sample data

Upload these after seeding a company:

- `samples/sap_fuel_procurement_export.csv`
- `samples/utility_electricity_portal_export.csv`
- `samples/corporate_travel_export.csv`

## Deployment notes

Local-only submissions will not be reviewed. This repo includes a concrete deployment path:

### Option A: Docker Compose (recommended for reviewers)

From repo root:

```powershell
docker compose up --build
```

- Frontend: `http://localhost:8080`
- Backend API: `http://localhost:8000/api`

Notes:
- Backend runs migrations automatically on container start.
- To seed demo data inside Docker, set `SEED_DEMO=true` on the `backend` service.

### Option B: Render/Railway (backend) + Vercel/Netlify (frontend)

Backend (Render/Railway):
- Runtime: Python 3.12
- Start command: `gunicorn esg_backend.wsgi:application --bind 0.0.0.0:$PORT --workers 2`
- Required env vars:
  - `DATABASE_URL` (Postgres)
  - `DJANGO_SECRET_KEY`
  - `DJANGO_DEBUG=false`
  - `DJANGO_ALLOWED_HOSTS=<your-domain>`
  - `CORS_ALLOWED_ORIGINS=<frontend-origin>` (or set `CORS_ALLOW_ALL_ORIGINS=true` for review)

Frontend (Vercel/Netlify):
- Build: `npm run build`
- Output: `dist/`
- Env var: `VITE_API_BASE_URL=https://<your-backend-domain>/api`

See `DEPLOYMENT.md` for a reviewer-friendly checklist.
