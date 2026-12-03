from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from sqlalchemy import text

from app.core.config import settings
from app.core.database import close_db, engine
from app.core.exceptions import AppException, app_exception_handler


@asynccontextmanager
async def lifespan(_: FastAPI):
    yield
    close_db()


app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    lifespan=lifespan,
)

app.add_exception_handler(AppException, app_exception_handler)

# Mount portable app routers here, e.g.:
#   from app.users.router import router as users_router
#   api_router.include_router(users_router)
api_router = APIRouter(prefix="/api/v1")

app.include_router(api_router)


@app.get("/health", tags=["health"])
def health_check():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return {"status": "ok"}
