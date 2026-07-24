"""Application configuration loaded from environment variables."""

import re
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "postgresql://postgres:postgres@localhost:5432/complaint_qms"
    gemini_api_key: str = ""
    gemini_models: str = "models/gemini-2.5-flash,models/gemini-2.5-pro,models/gemini-2.0-flash"
    gemini_cooldown_seconds: int = 50
    app_name: str = "AIVOA Customer Complaint Management System"
    app_env: str = "development"
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    max_upload_size_mb: int = 10

    @property
    def api_key_list(self) -> list[str]:
        """Support multiple comma-separated Gemini API keys; also extracts AIzaSy keys from malformed strings."""
        if not self.gemini_api_key:
            return []
        keys = re.findall(r"AIzaSy[A-Za-z0-9_-]+", self.gemini_api_key)
        if keys:
            return list(dict.fromkeys(keys))
        return [k.strip() for k in self.gemini_api_key.split(",") if k.strip()]

    @property
    def model_list(self) -> list[str]:
        return [m.strip() for m in self.gemini_models.split(",") if m.strip()]

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
