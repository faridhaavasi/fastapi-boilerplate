# Architecture

Minimal FastAPI modular monolith ready for new features.

## Overview

| Piece | Role |
|-------|------|
| `app/main.py` | App factory, lifespan, `/health`, `/api/v1` mount point |
| `app/core/` | Config, DB, exceptions, JWT/password helpers |
| Portable apps | Feature packages under `app/<name>/` (none yet) |
| PostgreSQL | Primary data store |
| Redis | Configured for cache/queue when you need it |
| Alembic | Schema migrations |
| smtp4dev | Local email catcher in dev/stage |

## Current API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | DB connectivity check |
| GET | `/docs` | Swagger UI |

## Runtime diagram

```text
Client
  │ REST
  ▼
FastAPI (app/main.py)
  ├── GET /health
  └── /api/v1  →  portable app routers
        │
        ├── PostgreSQL
        └── Redis (optional usage)
```

## Environments

| Env | Compose overlay | Image target | Notes |
|-----|-----------------|--------------|-------|
| Development | `docker-compose.dev.yml` | `development` | reload + bind-mount + smtp4dev |
| Staging | `docker-compose.stage.yml` | `production` | prod-like, smtp4dev, separate ports |
| Production | `docker-compose.prod.yml` | `production` | no bind-mount, no smtp4dev, DB/Redis internal |

## Configuration

Loaded from environment / `.env` via `app/core/config.py`.

| Variable | Purpose |
|----------|---------|
| `APP_NAME` | Application title |
| `DEBUG` | SQL echo / debug flag |
| `DATABASE_URL` | SQLAlchemy URL (set by Compose from `POSTGRES_*`) |
| `REDIS_URL` | Redis connection string |
| `SECRET_KEY` | JWT signing key (32+ chars) |
| `SMTP_*` | Outbound email settings |

See [STRUCTURE.md](STRUCTURE.md) for folder conventions and how to add apps.
