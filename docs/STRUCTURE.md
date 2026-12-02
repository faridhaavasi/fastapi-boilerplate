# Project Structure

This document describes the architecture and folder layout of the FastAPI backend.

---

## Overview

The project follows a **layered modular** layout under `app/`, with shared infra in `app/core/` and features split across api / services / repositories / models.

```
project/
├── .env.example / .env.*.example   # Env templates (dev / stage / prod)
├── docker-compose.yml              # Shared base services
├── docker-compose.dev.yml          # Development overrides
├── docker-compose.stage.yml        # Staging overrides
├── docker-compose.prod.yml         # Production overrides
├── Dockerfile                      # Multi-stage image (development | production)
├── requirements.txt
├── alembic.ini
├── alembic/                        # Database migrations
├── docs/
│   ├── ARCHITECTURE.md
│   └── STRUCTURE.md
└── app/                            # Application source code
    ├── main.py
    ├── api/v1/
    ├── core/
    ├── dependencies/
    ├── models/
    ├── repositories/
    ├── schemas/
    ├── services/
    └── tests/
```

---

## Application Layers

> **No `views/` layer.** Unlike Django, FastAPI does not use a separate view layer.
> Request validation and response serialization are handled by **Pydantic schemas** in `schemas.py`.
> Route handlers live directly in `router.py`.

### 1. Entry Point — `service/main.py`

Creates the FastAPI application, mounts Swagger UI, and registers all module routers under `/api/v1`.

```python
app.include_router(api_router, prefix="/api/v1")
```

### 2. Core — `service/core/`

Shared code used across all modules. **Do not put feature-specific logic here.**

| File            | Purpose                                              |
|-----------------|------------------------------------------------------|
| `config.py`     | Application settings via `pydantic-settings`         |
| `database.py`   | SQLAlchemy engine and session factory                |
| `base_model.py` | SQLAlchemy declarative `Base` class                  |
| `deps.py`       | Shared FastAPI dependencies (e.g. `get_db`)        |

### 3. Modules — `service/modules/`

Each feature is a self-contained folder. A module may include:

| File         | Required | Purpose                                      |
|--------------|----------|----------------------------------------------|
| `router.py`  | Yes      | `APIRouter` instance and endpoint handlers   |
| `schemas.py` | Yes      | Pydantic request/response models             |
| `model.py`   | No       | SQLAlchemy ORM entity (only if module uses DB) |

#### Current modules

```
modules/
├── router.py           # Aggregates all module routers into api_router
├── health/
│   ├── schemas.py      # HealthResponse
│   └── router.py       # GET /api/v1/health
└── user/
    ├── model.py        # User SQLAlchemy model
    ├── schemas.py      # UserCreate, UserRead
    └── router.py       # GET/POST /api/v1/users
```

#### Request flow

```
HTTP Request
    ↓
main.py  (FastAPI app)
    ↓
modules/router.py  (api_router)
    ↓
modules/<name>/router.py  (endpoint handler)
    ↓
modules/<name>/schemas.py  (validation & serialization)
    ↓
modules/<name>/model.py  (database, if applicable)
    ↓
HTTP Response
```

---

## Naming Conventions

This project uses standard **FastAPI** naming — not Django-style names.

**Do not create:** `views/`, `controllers/`, `templates/` (unless you add server-side HTML rendering later).

**Use instead:**

| Django-style (avoid) | FastAPI-style (use) |
|----------------------|---------------------|
| `views.py`           | `schemas.py`        |
| `views/` folder        | — (not needed)      |
| `controllers.py`     | `router.py`         |
| `UserView`             | `UserRead`          |

### Files

| Name         | Usage                                        |
|--------------|----------------------------------------------|
| `router.py`  | Route definitions and handler functions      |
| `schemas.py` | Pydantic models for input/output             |
| `model.py`   | Single SQLAlchemy ORM class per file         |
| `deps.py`    | Dependency injection callables               |

### Pydantic schemas

Use action-based suffixes:

| Suffix   | Example       | Usage                    |
|----------|---------------|--------------------------|
| `Create` | `UserCreate`  | POST request body        |
| `Read`   | `UserRead`    | Response model           |
| `Update` | `UserUpdate`  | PATCH/PUT request body   |

### Routers

Each module exports a single `router` object:

```python
# modules/user/router.py
router = APIRouter()

@router.get("", response_model=list[UserRead])
async def list_users(...):
    ...
```

---

## Adding a New Module

Example: adding a `film` module.

### Step 1 — Create the folder and files

```
service/modules/film/
├── model.py       # optional
├── schemas.py
└── router.py
```

**`schemas.py`**

```python
from pydantic import BaseModel

class FilmCreate(BaseModel):
    title: str

class FilmRead(BaseModel):
    id: int
    title: str

    model_config = {"from_attributes": True}
```

**`router.py`**

```python
from fastapi import APIRouter
from modules.film.schemas import FilmRead

router = APIRouter()

@router.get("", response_model=list[FilmRead])
async def list_films():
    return []
```

### Step 2 — Register the router

In `service/modules/router.py`:

```python
from modules.film.router import router as film_router

api_router.include_router(film_router, prefix="/films", tags=["films"])
```

### Step 3 — Register the ORM model (if applicable)

In `service/alembic/env.py`, add:

```python
import modules.film.model  # noqa: F401
```

Then generate and apply a migration:

```bash
cd service
alembic revision --autogenerate -m "add films table"
alembic upgrade head
```

---

## Database & Migrations

| Path                    | Purpose                              |
|-------------------------|--------------------------------------|
| `service/alembic.ini`   | Alembic config                       |
| `service/alembic/env.py`| Migration runtime & model registry   |
| `service/alembic/versions/` | Migration revision files         |

All SQLAlchemy models must inherit from `core.base_model.Base` and be imported in `alembic/env.py` so Alembic can detect schema changes.

---

## Configuration

Environment variables are loaded from a `.env` file in the **project root** (one level above `service/`).

Copy the template to get started:

```bash
cp .env.example .env
```

| Variable                  | Description                          |
|---------------------------|--------------------------------------|
| `APP_NAME`                | Application title                    |
| `DEBUG`                   | Debug mode flag                      |
| `SQLALCHEMY_DATABASE_URL` | PostgreSQL connection string       |
| `JWT_SECRET_KEY`          | Secret key for JWT tokens            |
| `REDIS_URL`               | Redis connection string              |

---

## Docker Services

Shared base is `docker-compose.yml` (`backend`, `db`, `redis`).  
Environment overlays add ports, reload, and smtp4dev where needed.

| Env   | Command |
|-------|---------|
| Dev   | `docker compose -f docker-compose.yml -f docker-compose.dev.yml --env-file .env.dev up --build` |
| Stage | `docker compose -f docker-compose.yml -f docker-compose.stage.yml --env-file .env.stage up --build -d` |
| Prod  | `docker compose -f docker-compose.yml -f docker-compose.prod.yml --env-file .env.prod up --build -d` |

| Service    | Dev port | Stage port | Prod        | Purpose            |
|------------|----------|------------|-------------|--------------------|
| `backend`  | 8000     | 8001       | `APP_PORT`  | FastAPI app        |
| `db`       | 5432     | 5433       | internal    | PostgreSQL 16      |
| `redis`    | 6379     | 6380       | internal    | Redis              |
| `smtp4dev` | 5000     | 5001       | —           | Local SMTP testing |

---

## API Endpoints

| Method | Path              | Module | Description   |
|--------|-------------------|--------|---------------|
| GET    | `/`               | —      | Root welcome  |
| GET    | `/api/v1/health`  | health | Health check  |
| GET    | `/api/v1/users`   | user   | List users    |
| POST   | `/api/v1/users`   | user   | Create user   |
| GET    | `/doc`            | —      | Swagger UI    |

---

## Design Principles

1. **One module per feature** — keep related code together; avoid cross-module imports when possible.
2. **Thin routers** — route handlers orchestrate; move complex logic to a `service.py` inside the module when it grows.
3. **Schemas are the contract** — all API input/output goes through Pydantic models in `schemas.py`.
4. **Core stays generic** — never import from `modules/` inside `core/`.
5. **FastAPI idioms** — use `router.py`, `schemas.py`, `Depends`, and `APIRouter`; avoid Django-style naming.
