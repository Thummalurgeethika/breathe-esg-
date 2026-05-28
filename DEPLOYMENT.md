# Deployment (mandatory)

This project is designed to be reviewable as a deployed system (not just “runs on my laptop”).

## 1) One-command deployment (Docker Compose)

Prereqs: Docker Desktop + `docker compose`.

From repo root:

```powershell
docker compose up --build
```

Endpoints:
- Frontend: `http://localhost:8080`
- Backend: `http://localhost:8000/api`

Common reviewer flow:
1. Bring stack up.
2. Open frontend and login (use seeded demo user if you enabled `SEED_DEMO=true`).
3. Upload sample CSVs from `samples/`.
4. Review/approve/reject records and inspect audit logs.

### Optional: seed demo data in Docker

Edit `docker-compose.yml` and add:

```yaml
environment:
  SEED_DEMO: "true"
```

## 2) Cloud deployment (Render/Railway + Vercel/Netlify)

This is the “real” production-style split: API as a service + static frontend hosting.

### Backend (Render/Railway)

Required environment variables:
- `DATABASE_URL` (managed Postgres recommended)
- `DJANGO_SECRET_KEY` (random 50+ chars)
- `DJANGO_DEBUG=false`
- `DJANGO_ALLOWED_HOSTS=<your-backend-domain>`
- `CORS_ALLOWED_ORIGINS=<your-frontend-origin>`

Start command:

```bash
gunicorn esg_backend.wsgi:application --bind 0.0.0.0:$PORT --workers 2
```

Release steps:
1. Provision Postgres and set `DATABASE_URL`.
2. Deploy backend.
3. Run migrations (most platforms support a “release command”; otherwise run `python manage.py migrate` once via a console).

### Frontend (Vercel/Netlify)

Build settings:
- Install: `npm ci`
- Build: `npm run build`
- Output directory: `dist`
- Environment variable: `VITE_API_BASE_URL=https://<your-backend-domain>/api`

## What breaks in real deployments (why this doc exists)

Even if local dev works, deployments often fail due to:
- `ALLOWED_HOSTS`/CORS misconfig (frontend can’t call backend).
- Missing `DATABASE_URL`/migrations (backend boots but errors on DB access).
- “Build-time env vars” for the frontend (Vite bakes `VITE_*` into the bundle).
- Differences in CSV encodings, delimiters, and headers across tenants and regions.

