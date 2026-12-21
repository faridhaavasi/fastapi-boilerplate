# Project Structure

Empty FastAPI boilerplate with shared infra in `app/core/` and features as **portable apps** under `app/<app_name>/`.

## Layout

```text
project/
├── .env.*.example
├── docker-compose.yml
├── docker-compose.dev.yml
├── docker-compose.stage.yml
├── docker-compose.prod.yml
├── Dockerfile
├── requirements.txt
├── alembic.ini
├── alembic/
└── app/
    ├── main.py
    └── core/
        ├── config.py
        ├── database.py
        ├── deps.py
        ├── exceptions.py
        └── security.py
```

## Core (`app/core/`)

Shared infrastructure only. Do **not** put feature logic here.

| File | Purpose |
|------|---------|
| `config.py` | Settings via `pydantic-settings` |
| `database.py` | Engine, session, `Base`, `TimestampMixin`, `get_db` |
| `security.py` | Password hash + JWT helpers |
| `deps.py` | Auth dependency (`get_authenticated_user_id`) |
| `exceptions.py` | `AppException` and common subclasses |

## Portable apps

Each feature lives in its own package:

```text
app/<app_name>/
  router.py
  models.py        # optional
  <feature>/
    router.py
    schemas.py
    service.py
    models.py        # optional
    repository.py    # optional
```

### Add a feature

1. Create the package under `app/<app_name>/`.
2. Mount the router in `app/main.py`:

```python
from app.users.router import router as users_router

api_router.include_router(users_router)
```

3. Define ORM models in `models.py` at the app or feature level and inherit from `app.core.database.Base`. Alembic imports these modules before reading the shared metadata.

4. Generate a migration:

```bash
alembic revision --autogenerate -m "add users"
alembic upgrade head
```

## Naming

| Use | Avoid |
|-----|-------|
| `router.py` | `views.py`, `controllers.py` |
| `schemas.py` (`Create` / `Read` / `Update`) | Django-style form classes |
| `models.py` | mixing API schemas into ORM files |

## Request flow

```text
HTTP Request
  → app/main.py
  → /api/v1
  → app/<app_name>/router.py
  → schemas → service → repository/models
  → HTTP Response
```

## Docker services

| Service | Dev | Stage | Prod | Purpose |
|---------|-----|-------|------|---------|
| `backend` | 8000 | 8001 | `APP_PORT` | FastAPI |
| `db` | 5432 | 5433 | internal | PostgreSQL 16 |
| `redis` | 6379 | 6380 | internal | Redis |
| `smtp4dev` | 5000 | 5001 | — | Local SMTP UI |

## Design principles

1. One portable app per feature domain.
2. Keep routers thin; put logic in `service.py`.
3. API contracts live in Pydantic schemas.
4. `core/` must not import feature apps.
