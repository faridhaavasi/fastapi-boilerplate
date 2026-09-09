# fastapi-boilerplate

A ready-to-use template for quickly starting new FastAPI projects.

## Installation & Run

### 1 — Clone the repository

```bash
git clone https://github.com/faridhaavasi/fastapi-boilerplate.git
cd fastapi-boilerplate
```

### 2 — Create a `.env` file

Copy the example file in the project root (next to `docker-compose.yml`):

```bash
cp .env.example .env
```

```env
SQLALCHEMY_DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/postgres
JWT_SECRET_KEY=change-me
REDIS_URL=redis://localhost:6379/0
```

Use `localhost` when running the app on the host. Docker Compose overrides the database and Redis hosts to `db` and `redis` inside the backend container.

### 3 — Create a virtual environment

**Linux / macOS**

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

### 4 — Run with Docker Compose

From the project root:

```bash
docker compose up --build
```

The API is available at `http://localhost:8000`. Health check: `http://localhost:8000/health`.

### 5 — Run tests

```bash
pytest
```

---

## Support

If you find this FastAPI boilerplate useful, please give it a star on GitHub.
