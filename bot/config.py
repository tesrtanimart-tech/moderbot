from __future__ import annotations

from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)

    BOT_TOKEN: str

    LOG_LEVEL: str = "INFO"

    DATABASE_URL: str = "sqlite+aiosqlite:///./data/moderator.db"
    REDIS_URL: Optional[str] = None

    DEFAULT_WARN_LIMIT: int = 3
    DEFAULT_MUTE_SECONDS: int = 3600

    ANTIFLOOD_ENABLED: bool = True
    ANTIFLOOD_BURST: int = 7
    ANTIFLOOD_PER_SECONDS: int = 5


settings = Settings()  # type: ignore[misc]
