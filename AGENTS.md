# Student Study Planner — contributor instructions

## Project identity and source of truth

- Student Study Planner is a Flask/Jinja2 coursework task planner. The immediate checkpoint is Milestone B only.
- `docs/project-specification.pdf` is the official requirements source.
- Milestone A and historical test records are preserved under `docs/archive/`; historical AWS descriptions and screenshots are not current deployment evidence.

## MVP and supported workflows

- Flask with server-rendered Jinja2, SQLAlchemy, and PostgreSQL.
- Create, list, filter (course/status/priority), retrieve, edit, status-update, and confirm-then-POST-delete tasks.
- Task fields are title, course, description, due date, priority, and status. Study-document uploads and S3 integration are not implemented.
- Do not add unapproved features, frameworks, services, or change business behavior without an explicit request.

## Project structure and architecture

- `app/`: application factory, routes, models, validation, templates, and static assets.
- `tests/`: pytest suite; test fixtures use in-memory SQLite.
- `Dockerfile`, `compose.yaml`: local Flask/Gunicorn `web` and PostgreSQL `db`.
- `compose.ec2.yaml`: separate EC2 configuration override; its presence does not prove deployment.
- `docs/archive/`: Milestone A and historical testing records.
- `submission/milestone-b/`: current report, evidence index, diagrams, and checkpoint evidence.
- Compose connects the app to `db:5432` on its network; PostgreSQL is not published to the host. Local database data uses named volume `postgres_data`.

## Coding and testing conventions

- Inspect existing routes, models, validation, templates, and tests before editing.
- Preserve the application factory/blueprint/SQLAlchemy structure and current behavior; prefer small maintainable changes.
- Keep server-side validation and explicit error handling. Add focused tests when application behavior changes.
- Run `source .venv/bin/activate && python -m pytest -q` for tests; report only commands actually run and their results.
- SQLite in automated tests is not a substitute for a PostgreSQL integration check.

## Docker, database, and persistence safety

- Keep `compose.yaml` as the local setup; use `compose.ec2.yaml` only when explicitly testing its intended configuration.
- Useful local commands: `docker compose config`, `docker compose build`, `docker compose up -d`, `docker compose ps`, and `docker compose logs -f web db`.
- Do not publish PostgreSQL port 5432. Keep credentials in environment configuration, not image layers or source.
- Local PostgreSQL persists in the named volume. Do not use `docker compose down -v` or otherwise delete database data without explicit approval.

## Secrets and AWS safety

- Never read or print `.env`. Never expose or commit credentials, tokens, private keys, or other secrets.
- Verify AWS facts against live authorized evidence before documenting them; proposals, diagrams, and archived audits are not proof of current state.
- Do not create, modify, delete, or deploy AWS resources, change IAM/network permissions, or incur cloud costs without explicit approval.
- Do not delete historical evidence or documentation without explicit approval.

## Git and change management

- Do not stage, commit, push, merge, or create branches without explicit approval.
- Preserve unrelated user changes. Do not use destructive Git commands to discard work.
- Treat AI-generated changes as unverified until reviewed and validated.
