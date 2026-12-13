# Student Study Planner

## 1. Project Overview

Student Study Planner is a server-rendered web application for university students to organize coursework and deadlines. Students can create, browse, filter, update, and remove study tasks.

## 2. Features

- Create tasks with a title, course, description, due date, priority, and status.
- List tasks and view an individual task.
- Filter by course, status, and priority.
- Edit task details or update status separately.
- Confirm task deletion before submitting a POST request.
- Validate required fields, date format, allowed statuses and priorities, and field lengths on the server.
- Check application/database connectivity and the task table at `GET /health`.

## 3. Technologies

Versions pinned in `requirements.txt`: Flask 3.1.3, Flask-SQLAlchemy 3.1.1, SQLAlchemy 2.0.59, psycopg 3.2.10, pytest 8.4.2, and Gunicorn 23.0.0. The Dockerfile uses `python:3.12-slim`; Compose uses `postgres:16-alpine`. Docker Engine and the Compose plugin provide the container runtime.

## 4. Architecture

The Flask `web` service handles HTTP requests and uses SQLAlchemy to store tasks in the PostgreSQL `db` service. Compose service discovery lets the app connect to `db:5432` on the Compose network. PostgreSQL has no published host port.

The web container listens on port 8000. The base Compose configuration publishes it to `${WEB_BIND_ADDRESS:-127.0.0.1}:${WEB_PORT:-5000}`; by default the app is reachable at `http://127.0.0.1:5000`. The EC2-specific override is configured for host port 80 and an `EBS_DATA_DIR` bind mount; this is configuration only and does not establish that AWS resources or a deployment exist.

Locally, PostgreSQL data is stored in the Compose named volume `postgres_data`. Compose waits for the database health check before starting the web service. PostgreSQL and the application each define health checks.

## 5. Repository Structure

```text
app/                              Flask application, routes, models, validation, templates
tests/                            Pytest application tests
Dockerfile                        Flask/Gunicorn image
compose.yaml                      Local web and PostgreSQL services
compose.ec2.yaml                  EC2-specific Compose override
docs/project-specification.pdf    Official course requirements
docs/archive/milestone-a/         Preserved proposal and proposed architecture
docs/archive/historical-testing/  Prior reports, logs, screenshots, and test records
submission/milestone-b/           Current checkpoint report and evidence index
```

## 6. Prerequisites

- Docker Engine and the Docker Compose plugin for the containerized setup.
- For running Flask outside Docker: Python 3.12 and a reachable PostgreSQL database.
- For the automated tests: Python 3.12 and the packages in `requirements.txt`; the test fixtures use in-memory SQLite.

## 7. Local Setup and Execution

Create a local environment file from the example, then replace the example database password with a private, URL-safe value. Do not commit `.env`.

```bash
cp .env.example .env
# Edit .env and set a private, URL-safe POSTGRES_PASSWORD.
docker compose config
docker compose build
docker compose up -d
```

Open <http://127.0.0.1:5000/tasks>. Inspect status with `docker compose ps` and logs with `docker compose logs -f web db`. Stop the services with `docker compose down`.

## 8. Configuration

| Variable | Use |
|---|---|
| `POSTGRES_DB` | PostgreSQL database name in Compose |
| `POSTGRES_USER` | PostgreSQL role in Compose |
| `POSTGRES_PASSWORD` | Local Compose database password; choose a private URL-safe value |
| `WEB_PORT` | Host port for the local web service; defaults to `5000` |
| `WEB_BIND_ADDRESS` | Host bind address; defaults to `127.0.0.1` |
| `DATABASE_URL` | SQLAlchemy URL; Compose constructs it using the `db` service, while direct local Flask execution requires it in the environment |
| `EBS_DATA_DIR` | Required by `compose.ec2.yaml` for the PostgreSQL bind mount; must identify the mounted data directory when that override is used |

The variable names and Compose use are defined by `.env.example`, `compose.yaml`, and `compose.ec2.yaml`. No real credentials belong in the repository.

## 9. Application Routes

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Redirect to the task list |
| GET | `/tasks` | List tasks; supports `course`, `status`, and `priority` query filters |
| GET | `/tasks/new` | Show task creation form |
| POST | `/tasks` | Validate and create a task |
| GET | `/tasks/<int:task_id>` | Show task details |
| GET, POST | `/tasks/<int:task_id>/edit` | Show edit form; validate and save changes |
| POST | `/tasks/<int:task_id>/status` | Update task status |
| GET | `/tasks/<int:task_id>/delete` | Show deletion confirmation |
| POST | `/tasks/<int:task_id>/delete` | Delete the confirmed task |
| GET | `/health` | Check database connectivity and task table; returns HTTP 503 on database failure |

## 10. Testing

```bash
source .venv/bin/activate
python -m pytest -q
```

The test fixtures create an isolated in-memory SQLite database. This verifies application behavior without PostgreSQL; it is not PostgreSQL integration evidence. PostgreSQL Compose checks must be run separately and recorded with their actual results. Prior B3.1 outputs remain under `docs/archive/historical-testing/` but are not fresh evidence for this submission.

## 11. Persistence and Data Safety

The local Compose database uses the named volume `postgres_data`, which retains PostgreSQL files when containers are recreated or stopped with `docker compose down`. **Do not run `docker compose down -v` unless permanent deletion of the local database is explicitly intended.** The EC2 override uses `EBS_DATA_DIR` as a bind mount when configured; its existence or state on AWS must be verified independently.

## 12. Documentation and Submission

- [Milestone B submission](submission/milestone-b/)
- [Milestone B report](submission/milestone-b/Milestone-B-Report.md)
- [Milestone B PDF report](submission/milestone-b/Milestone-B-Report.pdf)
- [Milestone B evidence index](submission/milestone-b/evidence-index.md)
- [Milestone B as-built architecture diagram](submission/milestone-b/evidence/04-architecture/milestone-b-architecture.png)
- [Milestone B project status](PROJECT_STATUS.md)

The official specification and historical archives remain in the repository but are intentionally excluded from the Milestone B ZIP package.
