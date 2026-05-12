"""Application configuration loaded from the environment."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # Core
    environment: Literal["development", "staging", "production"] = "development"
    secret_key: str = "dev-secret-change-me"
    log_level: str = "INFO"
    api_v1_prefix: str = "/api/v1"
    project_name: str = "ForgeOS"

    # Database
    database_url: str = (
        "postgresql+asyncpg://forgeos:forgeos@localhost:5432/forgeos"
    )

    # Cache / realtime
    redis_url: str | None = None

    # Vector memory (ChromaDB)
    chroma_host: str | None = None
    chroma_port: int = 8000
    chroma_path: str = ".chroma"
    chroma_collection: str = "forgeos_memory"

    # Auth
    access_token_expire_minutes: int = 60 * 24 * 7
    jwt_algorithm: str = "HS256"

    # CORS
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])

    # AI providers
    llm_provider: Literal["openai", "anthropic", "mock"] = "mock"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o"
    anthropic_api_key: str | None = None
    anthropic_model: str = "claude-3-5-sonnet-latest"
    embedding_model: str = "text-embedding-3-small"

    # Supabase
    supabase_url: str | None = None
    supabase_service_key: str | None = None
    supabase_bucket: str = "forgeos-artifacts"

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_cors(cls, value: object) -> object:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def effective_provider(self) -> str:
        """Resolve the provider, falling back to mock when no key is present."""
        if self.llm_provider == "openai" and self.openai_api_key:
            return "openai"
        if self.llm_provider == "anthropic" and self.anthropic_api_key:
            return "anthropic"
        return "mock"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
