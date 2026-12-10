from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    # Secure defaults: the checked-in example opts into the local demonstration.
    app_env: str = "production"
    enable_demo_auth: bool = False
    database_url: str = "sqlite:///./data/smart_community.db"
    session_hours: int = Field(default=12, ge=1, le=168)
    model_config = SettingsConfigDict(env_file=PROJECT_ROOT / ".env", extra="ignore", env_file_encoding="utf-8")

    @property
    def demo_enabled(self) -> bool:
        return self.app_env == "development" and self.enable_demo_auth


@lru_cache
def get_settings() -> Settings:
    return Settings()
