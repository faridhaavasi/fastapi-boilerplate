# FastAPI Boilerplate

Empty FastAPI starter with PostgreSQL, Redis, Alembic, JWT helpers, and Docker Compose for **dev / stage / prod**.

Feature code uses **portable apps**: each feature owns its router, schemas, service, models, and repository.

## Stack

- FastAPI + Uvicorn
- SQLAlchemy 2 + Alembic
- PostgreSQL 16
- Redis 7
- JWT / password helpers (`app/core/security.py`)
- smtp4dev (dev & stage only)

## Project layout

```text
app/
  main.py                 # FastAPI app, /health, mounts /api/v1
  core/                   # shared infra (config, db, security, deps, exceptions)
alembic/                  # migrations
docker-compose.yml        # shared base services
docker-compose.dev.yml
docker-compose.stage.yml
docker-compose.prod.yml
```

### Portable app pattern

Do **not** put feature code in global `api/`, `schemas/`, `models/`, or `services/` folders.

```text
app/<app_name>/
  router.py
  models.py                 # optional ORM models
  <feature>/
    router.py
    schemas.py
    service.py
    models.py               # optional
    repository.py           # optional
```

1. Create `app/<app_name>/...`
2. Include the app router in `app/main.py`
3. Define ORM models in `models.py` at the app or feature level and inherit from `app.core.database.Base`. Alembic imports those modules automatically.

### Current API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check (DB ping) |

Interactive docs: `http://localhost:8000/docs`

## Environments

| Env | Compose files | Env file | Notes |
|-----|---------------|----------|-------|
| Dev | `docker-compose.yml` + `docker-compose.dev.yml` | `.env.dev` | reload, bind-mount, smtp4dev, open DB/Redis |
| Stage | `docker-compose.yml` + `docker-compose.stage.yml` | `.env.stage` | prod-like image, smtp4dev, separate ports |
| Prod | `docker-compose.yml` + `docker-compose.prod.yml` | `.env.prod` | no bind-mount, no smtp4dev, DB/Redis internal |

Always pass `--env-file` for the matching env. Compose substitutes `${SECRET_KEY}`, `${POSTGRES_*}`, etc. from that file.

## Setup

```bash
git clone <repository-url>
cd fastapi-boilerplate
```

Create env files and set secrets (`POSTGRES_PASSWORD`, `SECRET_KEY` with **32+ chars**):

```bash
cp .env.dev.example .env.dev
cp .env.stage.example .env.stage
cp .env.prod.example .env.prod
```

Never commit real `.env.dev` / `.env.stage` / `.env.prod`.

## Run with Docker Compose

### Development

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml --env-file .env.dev up --build
```

- API: `http://localhost:8000`
- Docs: `http://localhost:8000/docs`
- smtp4dev: `http://localhost:5000`

If Postgres was previously started with empty/wrong credentials:

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml --env-file .env.dev down -v
docker compose -f docker-compose.yml -f docker-compose.dev.yml --env-file .env.dev up --build
```

### Staging

```bash
docker compose -f docker-compose.yml -f docker-compose.stage.yml --env-file .env.stage up --build -d
```

- API: `http://localhost:8001`
- smtp4dev: `http://localhost:5001`

### Production

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml --env-file .env.prod up --build -d
```

- API: `http://localhost:8000` (or `APP_PORT` from `.env.prod`)
- Configure real `SMTP_HOST` / `SMTP_PORT` in `.env.prod`

### Stop

```bash
# dev
docker compose -f docker-compose.yml -f docker-compose.dev.yml --env-file .env.dev down

# stage
docker compose -f docker-compose.yml -f docker-compose.stage.yml --env-file .env.stage down

# prod
docker compose -f docker-compose.yml -f docker-compose.prod.yml --env-file .env.prod down
```

## Local virtualenv (optional)

**Linux / Mac**

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Windows**

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

For local (non-Docker) runs, copy env values into a local `.env` and point `DATABASE_URL` / `REDIS_URL` / `SMTP_*` at `localhost`.

```bash
uvicorn app.main:app --reload
```

## Migrations

Container startup runs Uvicorn directly. Run Alembic manually when the project has migrations to apply.

After adding or changing a model, generate and review the migration before applying it.

```bash
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

More detail: [docs/STRUCTURE.md](docs/STRUCTURE.md)
