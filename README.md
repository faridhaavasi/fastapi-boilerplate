# fastapi-boilerplate

A ready-to-use template for quickly starting new FastAPI projects.

## Project layout

```text
app/                       # application code
  api/v1/                  # HTTP routers
  core/                    # config, database, security, exceptions
  dependencies/            # FastAPI dependencies
  models/                  # SQLAlchemy models
  repositories/            # DB access
  schemas/                 # Pydantic schemas
  services/                # business logic
  tests/                   # pytest suite
alembic/                   # migrations
docker-compose.yml         # shared base services
docker-compose.dev.yml     # development overrides
docker-compose.stage.yml   # staging overrides
docker-compose.prod.yml    # production overrides
```

## Environments

| Env   | Compose files                                      | Env file   | Notes                                      |
|-------|----------------------------------------------------|------------|--------------------------------------------|
| Dev   | `docker-compose.yml` + `docker-compose.dev.yml`    | `.env.dev` | reload, bind-mount, smtp4dev, open DB/Redis |
| Stage | `docker-compose.yml` + `docker-compose.stage.yml`  | `.env.stage` | prod-like image, smtp4dev, separate ports |
| Prod  | `docker-compose.yml` + `docker-compose.prod.yml`   | `.env.prod` | no bind-mount, no smtp4dev, DB/Redis internal |

## Setup

```bash
git clone <repository-url>
cd <project-directory>
```

Create env files and set secrets (`POSTGRES_PASSWORD`, `SECRET_KEY` with 32+ chars):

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

For local (non-Docker) runs, point `DATABASE_URL` / `REDIS_URL` / `SMTP_*` at `localhost` in a local `.env`.

## Support

If you find this FastAPI boilerplate useful, please give it a ⭐ on GitHub.
