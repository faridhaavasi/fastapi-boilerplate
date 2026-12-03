from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "FastAPI Boilerplate"
    DEBUG: bool = False

    DATABASE_URL: str = Field(
        ...,
        description="SQLAlchemy database URL. Set via DATABASE_URL env var.",
    )

    REDIS_URL: str = "redis://localhost:6379/0"

    SMTP_HOST: str = "localhost"
    SMTP_PORT: int = 2525
    SMTP_FROM: str = "noreply@example.com"

    SECRET_KEY: str = Field(
        ...,
        min_length=32,
        description="JWT signing key. Set via SECRET_KEY env var.",
    )
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    VERIFY_TOKEN_EXPIRE_MINUTES: int = 30


settings = Settings()
