from pathlib import Path

from alembic.config import Config

from core.config import settings
from core.database import Base, engine, get_db


ROOT = Path(__file__).resolve().parents[1]
SERVICE = ROOT / "service"


def test_settings_load():
    assert settings.SQLALCHEMY_DATABASE_URL
    assert settings.JWT_SECRET_KEY
    assert settings.REDIS_URL


def test_database_metadata_exists():
    assert Base.metadata is not None
    assert engine is not None
    assert callable(get_db)


def test_alembic_config_and_versions_dir():
    versions = SERVICE / "alembic" / "versions"
    assert versions.is_dir()

    cfg = Config(str(SERVICE / "alembic.ini"))
    assert cfg.get_main_option("script_location") == "alembic"
