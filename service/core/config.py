from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


def _env_file() -> str:
    here = Path(__file__).resolve()
    candidates = [
        here.parents[2] / ".env",
        here.parents[1] / ".env",
        Path.cwd() / ".env",
    ]
    for path in candidates:
        if path.is_file():
            return str(path)
    return ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=_env_file(),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    SQLALCHEMY_DATABASE_URL: str = (
        "postgresql+psycopg2://postgres:postgres@localhost:5432/postgres"
    )
    JWT_SECRET_KEY: str = "change-me"
    REDIS_URL: str = "redis://localhost:6379/0"


settings = Settings()
