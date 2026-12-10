# Student Study Planner

A lightweight web application for university students to create, browse, filter, and update academic tasks. Built with Python, Flask, Jinja2, SQLAlchemy, and PostgreSQL.

## Status

**Milestone B1 — application foundation.** Task creation, retrieval, filtering, updating, server-side validation, and a database-backed health check are implemented and tested. Docker, Compose, S3 attachments, and AWS deployment are not implemented yet (B2 and later). No AWS resources exist.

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
├── .env.example
├── pytest.ini
├── requirements.txt
├── run.py                   # Flask entry point
└── README.md
```

## Prerequisites

- Python 3.12 or newer
- PostgreSQL 14 or newer, running locally or reachable over the network

Docker is not required for this milestone.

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

3. Configure the connection string. Copy `.env.example` to `.env`, edit the credentials, then export it in the current shell:

   ```bash
   cp .env.example .env
   set -a; source .env; set +a
   ```

   `DATABASE_URL` is required and must use the `postgresql+psycopg://` SQLAlchemy driver prefix. Do not commit `.env` or real credentials.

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
| `DATABASE_URL` | Yes | SQLAlchemy database URL, e.g. `postgresql+psycopg://user:password@localhost:5432/study_planner` |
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
