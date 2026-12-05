from __future__ import annotations

from unittest.mock import Mock

from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy.exc import OperationalError

from application.config import Settings
from application.main import create_app


def make_settings(**overrides: str) -> Settings:
    values = {
        "database_url": "postgresql+psycopg://test-user:test-password@127.0.0.1:5432/test-db",
        "environment": "test",
    }
    values.update(overrides)
    return Settings(**values)


def test_root_endpoint() -> None:
    app = create_app(make_settings())
    with TestClient(app) as client:
        response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"name": "DevSecOps Automation Platform", "status": "ok"}


def test_liveness_endpoint_does_not_require_database() -> None:
    app = create_app(make_settings())
    app.state.database_engine.connect = Mock(side_effect=AssertionError("must not connect"))
    with TestClient(app) as client:
        response = client.get("/api/v1/health/live")
    assert response.status_code == 200
    assert response.json() == {"status": "alive"}


def test_readiness_endpoint_when_database_is_available() -> None:
    app = create_app(make_settings())
    connection = Mock()
    connection.__enter__ = Mock(return_value=connection)
    connection.__exit__ = Mock(return_value=False)
    app.state.database_engine.connect = Mock(return_value=connection)
    with TestClient(app) as client:
        response = client.get("/api/v1/health/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ready", "checks": {"database": "available"}}


def test_readiness_database_failure_is_generic_and_unavailable() -> None:
    app = create_app(make_settings())
    app.state.database_engine.connect = Mock(
        side_effect=OperationalError("connect", {}, Exception("private database detail"))
    )
    with TestClient(app) as client:
        response = client.get("/api/v1/health/ready")
    assert response.status_code == 503
    assert response.json() == {
        "detail": {"status": "not_ready", "checks": {"database": "unavailable"}}
    }
    assert "private database detail" not in response.text


def test_configuration_rejects_non_postgres_database_url() -> None:
    try:
        Settings(database_url="sqlite:///./local.db", environment="test")
    except ValidationError as exc:
        assert "postgresql+psycopg" in str(exc)
    else:
        raise AssertionError("invalid database URL unexpectedly accepted")


def test_configuration_rejects_incomplete_postgres_url() -> None:
    try:
        Settings(database_url="postgresql+psycopg://", environment="test")
    except ValidationError as exc:
        assert "host and database" in str(exc)
    else:
        raise AssertionError("incomplete database URL unexpectedly accepted")


def test_configuration_loads_app_prefixed_environment(monkeypatch) -> None:
    monkeypatch.setenv("APP_ENVIRONMENT", "staging")
    monkeypatch.setenv("APP_LOG_LEVEL", "DEBUG")
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://test-user:test-password@127.0.0.1:5432/test-db",
    )
    configured = Settings(_env_file=None)
    assert configured.environment == "staging"
    assert configured.log_level == "DEBUG"


def test_unknown_route_uses_structured_error_response() -> None:
    app = create_app(make_settings())
    with TestClient(app) as client:
        response = client.get("/does-not-exist")
    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}


def test_unhandled_error_is_redacted() -> None:
    app = create_app(make_settings())

    @app.get("/test-error")
    def raise_error() -> None:
        raise RuntimeError("internal database password detail")

    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get("/test-error")
    assert response.status_code == 500
    assert response.json() == {"detail": "Internal server error"}
    assert "password" not in response.text
