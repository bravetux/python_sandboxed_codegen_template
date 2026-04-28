"""Codegen agent settings."""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    llm_provider: Literal["anthropic", "openai"] = "{{ llm_provider }}"
    sandbox_provider: Literal["e2b", "modal"] = "{{ sandbox_provider }}"

    anthropic_api_key: str | None = None
    model_id: str = "claude-sonnet-4-6"
    openai_api_key: str | None = None
    openai_model_id: str = "gpt-4o"

    e2b_api_key: str | None = None
    modal_token_id: str | None = None
    modal_token_secret: str | None = None
    modal_app_name: str = "{{ project_slug }}"

    max_steps: int = Field(default=8, ge=1, le=50)
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    return Settings()
