# Student Study Planner

A lightweight web application for university students to create, browse, filter, update, and delete academic tasks. Built with Python, Flask, Jinja2, SQLAlchemy, and PostgreSQL.

## Status

**Milestone A artifacts present (instructor approval not verified); Milestone B local foundation verified; AWS deployment not started.**

| Area | State |
|---|---|
| Flask application, task CRUD, filters, validation, `/health` | Implemented; 30 tests pass |
| Dockerfile + two-service Compose stack | Implemented |
| Local Docker/PostgreSQL vertical slice | **Verified** — create, retrieve, update, and persistence across web-container recreation ([B3.1](docs/testing/B3.1-docker-postgres-integration.md)) |
| AWS environment audit | **Verified** — default VPC only; no EC2/EBS/S3 resources ([audit](docs/testing/aws/aws-environment-audit.md)) |
| AWS deployment | **Not deployed** — planning only ([runbook](docs/testing/aws/aws-deployment-runbook.md)) |
| Study-document uploads / S3 integration | **Not implemented** — no attachment route, no `boto3` |

The proposal and architecture are proposed designs. No EC2 instance, custom VPC, EBS volume, snapshot, or S3 bucket has been created or verified.

## Features and workflows

- **Create and update a task:** title, course, description, due date, priority, and status (`To Do`, `In Progress`, `Completed`).
- **Browse and retrieve tasks:** list and detail pages with course, status, and priority filters.
- **Delete a task:** confirmation page followed by a POST delete.
- **Validate on the server:** required fields, allowed priority/status values, field lengths, and real calendar dates.
- **Health check:** `/health` verifies database connectivity and the task table.
- **Persist in PostgreSQL:** tasks survive container recreation through the Compose named volume.

## Technology

Flask 3, Jinja2, SQLAlchemy 2, PostgreSQL 16 (Compose image), Docker, Docker Compose, Gunicorn. Tests use pytest with an in-memory SQLite database; SQLite is a test-only substitute, not the application database.

## Repository layout

```text
.
├── app/
│   ├── __init__.py          # Application factory and init-db command
│   ├── models.py            # SQLAlchemy setup and Task model
│   ├── routes.py            # Task pages, filters, delete, health endpoint
│   ├── validation.py        # Server-side form validation
│   ├── static/style.css
│   └── templates/
│       ├── base.html
│       ├── 404.html
│       ├── database_error.html
│       └── tasks/
│           ├── list.html
│           ├── form.html
│           ├── detail.html
│           └── delete.html
├── docs/
│   ├── project-specification.pdf
│   ├── proposal/            # Milestone A proposal (.md source, .pdf submission)
│   ├── architecture/        # Proposed AWS diagram (.dot source, .png)
│   └── testing/
│       ├── test-plan-and-results.md
│       ├── B3.1-docker-postgres-integration.md
│       ├── aws/
│       │   ├── aws-environment-audit.md
│       │   └── aws-deployment-runbook.md
│       └── evidence/b3.1/   # Raw text output and screenshots
├── tests/
│   ├── conftest.py
│   ├── test_health.py
│   └── test_tasks.py
├── .dockerignore
├── .env.example
├── Dockerfile
├── compose.yaml
├── pytest.ini
├── requirements.txt
├── run.py
└── README.md
```

## Prerequisites

- Docker Engine and the Docker Compose plugin, **or**
- Python 3.12+ and PostgreSQL 14+ for the non-Docker setup.

## Quick start (Docker Compose)

1. Create a local environment file and set a private, URL-safe database password:

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and set `POSTGRES_DB`, `POSTGRES_USER`, and a private `POSTGRES_PASSWORD`. Do not commit `.env`.

2. Validate, build, and start both services:

   ```bash
   docker compose config
   docker compose build
   docker compose up -d
   ```

3. Open <http://127.0.0.1:5000/tasks>. If you changed `WEB_PORT`, use that port.

4. Check status and follow logs:

   ```bash
   docker compose ps
   docker compose logs -f web db
   ```

5. Stop the services:

   ```bash
   docker compose down
   ```

PostgreSQL is reachable by the application as `db` only on the Compose network; its port is not published to the host. The named volume `postgres_data` preserves database files across `docker compose down` and container recreation. **`docker compose down -v` permanently deletes the local database.**

The web container waits for PostgreSQL's health check, runs `flask --app run init-db`, then starts Gunicorn. The application health check calls `/health`, which verifies database connectivity and the task table.

> **EC2 note:** binding to `0.0.0.0` only exposes the port; it does not restrict access. On EC2, set `WEB_BIND_ADDRESS=0.0.0.0` and use a narrowly scoped Security Group rule. See the [deployment runbook](docs/testing/aws/aws-deployment-runbook.md).

## Local Python setup (without Docker)

1. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Create the PostgreSQL role and database:

   ```bash
   sudo -u postgres psql
   ```

   ```sql
   CREATE ROLE study_planner LOGIN PASSWORD 'change-me';
   CREATE DATABASE study_planner OWNER study_planner;
   \q
   ```

3. Configure the connection string (replace the example credentials):

   ```bash
   export DATABASE_URL='postgresql+psycopg://study_planner:change-me@localhost:5432/study_planner'
   ```

   `DATABASE_URL` is required and must use the `postgresql+psycopg://` driver prefix. Do not commit real credentials.

4. Create the tables and run the development server:

   ```bash
   flask --app run init-db
   flask --app run run --debug
   ```

5. Open <http://127.0.0.1:5000/tasks>.

### Configuration

| Variable | Required | Purpose |
|---|---|---|
| `DATABASE_URL` | Yes for local Python setup | SQLAlchemy database URL; Compose sets it internally using the `db` hostname |
| `POSTGRES_DB` | Yes for Compose | PostgreSQL database name |
| `POSTGRES_USER` | Yes for Compose | PostgreSQL application role |
| `POSTGRES_PASSWORD` | Yes for Compose | Local PostgreSQL password; set a private value in `.env` |
| `WEB_PORT` | No | Host port for the web app; defaults to `5000` |
| `WEB_BIND_ADDRESS` | No | Host address for the web port; defaults to `127.0.0.1`. Set to `0.0.0.0` on EC2 and restrict inbound access with Security Group rules |
| `FLASK_APP` | No | The documented commands pass `--app run` explicitly |
| `FLASK_DEBUG` | No | Enables debug mode locally; never enable in production |

## Routes

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Redirect to the task list |
| GET | `/tasks` | List tasks; accepts `course`, `status`, and `priority` filters |
| GET | `/tasks/new` | Create-task form |
| POST | `/tasks` | Validate and save a new task |
| GET | `/tasks/<id>` | Show one task |
| GET | `/tasks/<id>/edit` | Edit form |
| POST | `/tasks/<id>/edit` | Validate and save changes |
| POST | `/tasks/<id>/status` | Update only the status |
| GET | `/tasks/<id>/delete` | Delete confirmation |
| POST | `/tasks/<id>/delete` | Delete the task |
| GET | `/health` | JSON health check; `200` when the database and schema are reachable, `503` otherwise |

Example health responses:

```json
{"status": "ok", "database": "connected"}
```

```json
{"status": "error", "database": "unavailable"}
```

## Tests

```bash
source .venv/bin/activate
python -m pytest
```

Verified result on 2026-12-12: **30 passed**. The suite uses an isolated in-memory SQLite database, so it runs without PostgreSQL. These tests verify application behaviour, not PostgreSQL integration; the PostgreSQL vertical slice is verified separately in [B3.1](docs/testing/B3.1-docker-postgres-integration.md).

## AWS deployment status

Not deployed. The verified baseline is a clean AWS Academy lab: default VPC only, no EC2 instance, no EBS volume, no snapshot, and no S3 bucket ([audit](docs/testing/aws/aws-environment-audit.md)). The ordered, approval-gated deployment procedure is in the [AWS deployment runbook](docs/testing/aws/aws-deployment-runbook.md). No AWS action is authorized by this README.

## Known limitations and remaining work

- No database migrations yet; `init-db` creates tables from the current model.
- No authentication, study-document uploads, notifications, or AWS integration.
- The development server is for local use only.
- Two Docker quality improvements with one measured comparison are not yet documented (R6).
- AWS evidence for R1–R5, R7, and the cloud half of R8 is missing; Milestone C (scripts, cost analysis, cleanup record, report, contribution log, AI declaration) is not started.
- Requirement and test status is tracked in [test-plan-and-results.md](docs/testing/test-plan-and-results.md).

## Documentation

- [Official course project specification](docs/project-specification.pdf)
- [Milestone A proposal — editable source](docs/proposal/proposal.md) / [submitted PDF](docs/proposal/proposal.pdf)
- [Proposed AWS architecture — PNG](docs/architecture/aws-architecture.png) / [DOT source](docs/architecture/aws-architecture.dot)
- [Test plan and results](docs/testing/test-plan-and-results.md)
- [B3.1 Docker/PostgreSQL verification](docs/testing/B3.1-docker-postgres-integration.md)
- [AWS environment audit](docs/testing/aws/aws-environment-audit.md)
- [AWS deployment runbook](docs/testing/aws/aws-deployment-runbook.md)
