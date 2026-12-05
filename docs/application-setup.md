# Application setup (Phase 1)

The API runs locally without AWS or any paid cloud service. Docker Compose is an optional local convenience for running PostgreSQL and the API together.

## Requirements

- Python 3.13
- A PostgreSQL instance for readiness to report ready
- Docker Engine and Docker Compose only for the optional container workflow

## Set up a local Python environment

From the repository root, create and activate a project-local virtual environment, then install the project and test dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
```

Edit `.env` for the local PostgreSQL instance. `DATABASE_URL` must use the `postgresql+psycopg://` scheme. The sample values are for local development only; do not reuse them in shared or deployed environments. The application does not log the URL.

Run the API from the repository root:

```powershell
python -m uvicorn application.main:app --reload
```

## Run tests

```powershell
python -m pytest
```

Tests use synthetic settings and mocked database connectivity; they do not require a running PostgreSQL instance or cloud resources.

## Run the local Docker environment

First inspect existing containers and confirm Docker Engine is available. Copy `.env.example` to `.env`, then start only this project's services:

```powershell
Copy-Item .env.example .env
docker compose up --build
```

The Compose project starts PostgreSQL and the API locally. PostgreSQL data is stored in the named `postgres_data` volume. Do not remove the volume as part of routine shutdown. To stop these services without deleting data, use `docker compose down` from this project directory. The API listens on the configured `APP_PORT` (default `8000`).

## API endpoints

| Method | Path | Meaning | Success response |
|---|---|---|---|
| GET | `/` | Service identity | `200`, name and `ok` status |
| GET | `/api/v1/health/live` | Process is serving requests; does not depend on PostgreSQL | `200`, `alive` |
| GET | `/api/v1/health/ready` | Executes `SELECT 1` against PostgreSQL | `200` when connected; generic `503` when unavailable |

Readiness errors do not include database URLs, credentials, or driver error details. An unhandled application error returns a generic `500` response while details are written only to structured server logs; do not put secrets in exception messages.
