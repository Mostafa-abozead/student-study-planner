# Student Study Planner

A lightweight web application for university students to create, browse, filter, and update academic tasks. Built with Python, Flask, Jinja2, SQLAlchemy, and PostgreSQL.

## Status

**Milestone B2 — local Docker foundation.** Task creation, retrieval, filtering, updating, server-side validation, and a database-backed health check are implemented and tested. Docker Compose runs the Flask application and PostgreSQL locally. Study-document uploads and AWS deployment are not implemented yet.

## Features

- Create tasks with a title, course, description, due date, priority, and status.
- View a task list and an individual task detail page.
- Filter tasks by course, status, and priority.
- Edit every task field, or update only the status from the detail page.
- Validate required fields, allowed priority/status values, field lengths, and due dates on the server.
- Report application and database health at `/health`.
- Persist tasks in PostgreSQL through `DATABASE_URL`.

Status values are `To Do`, `In Progress`, and `Completed`. Priority values are `Low`, `Medium`, and `High`.

## Repository layout

```text
.
├── app/
│   ├── __init__.py          # Application factory and init-db command
│   ├── models.py            # SQLAlchemy setup and Task model
│   ├── routes.py            # Task pages, filtering, and health endpoint
│   ├── validation.py        # Server-side form validation
│   ├── static/style.css
│   └── templates/
│       ├── base.html
│       ├── 404.html
│       ├── database_error.html
│       └── tasks/
│           ├── list.html
│           ├── form.html
│           └── detail.html
├── docs/                    # Course specification, proposal, architecture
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
├── run.py                   # Flask entry point
└── README.md
```

## Docker Compose setup

Prerequisites: Docker Engine and the Docker Compose plugin.

1. Copy the example environment file and change the example database password to a private, URL-safe value (for example, letters, numbers, hyphens, and underscores):

   ```bash
   cp .env.example .env
   ```

2. Validate, build, and start both services:

   ```bash
   docker compose config
   docker compose build
   docker compose up -d
   ```

3. Open <http://127.0.0.1:5000/tasks>. If you changed `WEB_PORT` in `.env`, use that port instead. `WEB_BIND_ADDRESS` defaults to `127.0.0.1` for local development. For an EC2 deployment, explicitly set `WEB_BIND_ADDRESS=0.0.0.0` to accept connections on the instance's network interfaces. Restrict external access with appropriately scoped AWS Security Group inbound rules; binding to `0.0.0.0` alone does not provide access control.

4. Check service health and follow logs:

   ```bash
   docker compose ps
   docker compose logs -f web db
   ```

5. Stop the services:

   ```bash
   docker compose down
   ```

PostgreSQL is reachable by the application as `db` only on the Compose network; its port is not published to the host. The Compose named volume `postgres_data` (created with the Compose project-name prefix) preserves database files when containers are recreated or stopped with `docker compose down`. Removing that volume with `docker compose down -v` permanently deletes the local database contents.

The web container waits for PostgreSQL's health check, then runs the existing `flask --app run init-db` command before starting Gunicorn. The application health check calls `/health`, which verifies database connectivity and the task table.

## Local Python setup

- Python 3.12 or newer and PostgreSQL 14 or newer, running locally or reachable over the network

Docker is only required for the Docker Compose setup above.

## Local setup

1. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Create the PostgreSQL role and database (replace the placeholder password):

   ```bash
   sudo -u postgres psql
   ```

   ```sql
   CREATE ROLE study_planner LOGIN PASSWORD 'change-me';
   CREATE DATABASE study_planner OWNER study_planner;
   \q
   ```

3. Configure the connection string in the current shell:

   ```bash
   export DATABASE_URL='postgresql+psycopg://study_planner:change-me@localhost:5432/study_planner'
   ```

   Replace the example credentials as needed. `DATABASE_URL` is required and must use the `postgresql+psycopg://` SQLAlchemy driver prefix. Do not commit `.env` or real credentials.

4. Create the tables:

   ```bash
   flask --app run init-db
   ```

5. Run the development server:

   ```bash
   flask --app run run --debug
   ```

6. Open <http://127.0.0.1:5000/tasks>.

### Configuration

| Variable | Required | Purpose |
|---|---|---|
| `DATABASE_URL` | Yes for local Python setup | SQLAlchemy database URL; Compose configures it internally using the `db` service hostname |
| `POSTGRES_DB` | Yes for Compose | PostgreSQL database name |
| `POSTGRES_USER` | Yes for Compose | PostgreSQL application role |
| `POSTGRES_PASSWORD` | Yes for Compose | Local PostgreSQL password; set a private value in `.env` |
| `WEB_PORT` | No | Host port for the web application; defaults to `5000` |
| `WEB_BIND_ADDRESS` | No | Host address for the web port; defaults to `127.0.0.1` locally. Set explicitly to `0.0.0.0` on EC2 and restrict inbound access with AWS Security Group rules. |
| `FLASK_APP` | No | Set to `run.py`; the documented commands pass `--app run` explicitly |
| `FLASK_DEBUG` | No | Enables debug mode for local development; never enable in production |

## Routes

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Redirect to the task list |
| GET | `/tasks` | List tasks; accepts `course`, `status`, and `priority` query filters |
| GET | `/tasks/new` | Show the create-task form |
| POST | `/tasks` | Validate and save a new task |
| GET | `/tasks/<id>` | Show one task |
| GET | `/tasks/<id>/edit` | Show the edit form |
| POST | `/tasks/<id>/edit` | Validate and save task changes |
| POST | `/tasks/<id>/status` | Update only the task status |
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

The test suite uses an isolated in-memory SQLite database so it runs without PostgreSQL. SQLite is a test-only substitute: these tests verify application behaviour, not PostgreSQL integration. Run the application against PostgreSQL for real database verification.

## Known limitations

- No database migrations yet; `init-db` creates tables from the current model. Schema changes will need a migration tool before data accumulates.
- No authentication, attachments, notifications, or AWS integration in this milestone.
- The development server is for local use only.

## Project documents

- [Official course project specification](docs/project-specification.pdf)
- [Milestone A proposal — editable source](docs/proposal/proposal.md)
- [Milestone A proposal — final two-page PDF](docs/proposal/proposal.pdf)
- [Proposed AWS architecture — PNG](docs/architecture/aws-architecture.png)
- [Proposed AWS architecture — editable DOT source](docs/architecture/aws-architecture.dot)
