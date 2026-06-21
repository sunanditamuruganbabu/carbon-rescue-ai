"""
Centralized application configuration.

All environment-dependent values flow through here so nothing is
hardcoded elsewhere in the codebase. Reads from a local .env file
(see .env.example) and falls back to sane defaults for local dev.
"""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    gemini_api_key: str = ""
    database_url: str = "sqlite:///./carbon.db"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def ai_coach_enabled(self) -> bool:
        """AI coach falls back to rule-based tips when no key is configured."""
        return bool(self.gemini_api_key)


@lru_cache
def get_settings() -> Settings:
    return Settings()
