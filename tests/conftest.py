"""Shared test setup; use only a synthetic local PostgreSQL URL."""

from __future__ import annotations

import os

os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+psycopg://test-user:test-password@127.0.0.1:5432/test-db",
)
