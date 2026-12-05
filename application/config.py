"""Environment-backed application settings."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import AliasChoices, Field, SecretStr, ValidationError, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError


class Settings(BaseSettings):
    """Runtime configuration. The database URL is required and never logged."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_prefix="APP_",
        extra="ignore",
    )

    app_name: str = "DevSecOps Automation Platform"
    environment: Literal["local", "test", "staging", "production"] = "local"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    database_url: SecretStr = Field(
        validation_alias=AliasChoices("DATABASE_URL", "APP_DATABASE_URL")
    )

    @field_validator("database_url")
    @classmethod
    def validate_postgres_url(cls, value: SecretStr) -> SecretStr:
        url = value.get_secret_value()
        try:
            parsed = make_url(url)
        except ArgumentError as exc:
            raise ValueError("DATABASE_URL is not a valid PostgreSQL URL") from exc
        if parsed.drivername != "postgresql+psycopg" or not parsed.host or not parsed.database:
            raise ValueError(
                "DATABASE_URL must use postgresql+psycopg and include a host and database"
            )
        return value


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load and cache settings from environment and the optional local .env."""
    return Settings()


__all__ = ["Settings", "ValidationError", "get_settings"]
