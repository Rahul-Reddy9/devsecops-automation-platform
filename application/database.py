"""SQLAlchemy engine construction and database readiness probe."""

from __future__ import annotations

from sqlalchemy import Engine, create_engine, text

from application.config import Settings


def create_database_engine(settings: Settings) -> Engine:
    """Create a pooled PostgreSQL engine without connecting during import."""
    return create_engine(
        settings.database_url.get_secret_value(),
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=5,
        pool_timeout=5,
    )


def check_database(engine: Engine) -> None:
    """Raise a SQLAlchemy error if a simple database round trip fails."""
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
