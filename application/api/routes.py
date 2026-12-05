"""HTTP endpoints for the service."""

from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException, Request, status
from sqlalchemy.exc import SQLAlchemyError

from application.database import check_database

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/", tags=["root"])
def root(request: Request) -> dict[str, str]:
    return {"name": request.app.title, "status": "ok"}


@router.get("/api/v1/health/live", tags=["health"])
def liveness() -> dict[str, str]:
    """Report that the process is serving requests; do not depend on the DB."""
    return {"status": "alive"}


@router.get("/api/v1/health/ready", tags=["health"])
def readiness(request: Request) -> dict[str, object]:
    """Report ready only when PostgreSQL responds to a minimal query."""
    try:
        check_database(request.app.state.database_engine)
    except SQLAlchemyError:
        logger.warning("Readiness check failed: database unavailable")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"status": "not_ready", "checks": {"database": "unavailable"}},
        ) from None
    return {"status": "ready", "checks": {"database": "available"}}
