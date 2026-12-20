"""Configuration de l'application, lue depuis les variables d'environnement / .env."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/safou_db"
    secret_key: str  # obligatoire : aucune valeur par défaut volontairement
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    models_dir: Path = Path("models_store")
    upload_dir: Path = Path("uploads")
    max_upload_mb: int = 8
    cors_origins: list[str] = ["http://localhost:5173"]
    device: str = "cpu"


@lru_cache
def get_settings() -> Settings:
    return Settings()
