"""Settings, read from environment variables or the api/.env file.

Secrets such as OPENROUTER_API_KEY live only in .env (ignored by git) or in the
hosting service's settings, never in the code.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "CV Tailor API"
    cors_origins: list[str] = ["http://localhost:3000"]

    openrouter_api_key: str | None = None
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_model_fast: str = "anthropic/claude-haiku-5.5"
    openrouter_model_writer: str = "anthropic/claude-sonnet-5.5"
    openrouter_app_title: str = "CV Tailor"
    openrouter_app_url: str = "http://localhost:3000"
    llm_timeout_seconds: float = 60.0

    @property
    def llm_configured(self) -> bool:
        return bool(self.openrouter_api_key and self.openrouter_api_key.strip())


@lru_cache
def get_settings() -> Settings:
    return Settings()
