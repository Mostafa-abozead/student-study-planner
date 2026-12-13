# Copilot Instructions

## Project scope and structure

- Keep work within the approved Student Study Planner coursework scope; the current checkpoint is Milestone B.
- The application uses Flask/Jinja2, SQLAlchemy, and PostgreSQL. Preserve the application factory, blueprint, model, and validation patterns.
- `app/` contains the application; `tests/` contains pytest tests; `submission/milestone-b/` contains the checkpoint report and evidence.
- `docs/project-specification.pdf` is the requirements source. Archived Milestone A and historical test records are not current deployment evidence.
- Do not add unapproved features, dependencies, services, or change task behavior.

## Coding and verification

- Keep changes surgical, validate input server-side, and surface errors using existing patterns.
- Run `source .venv/bin/activate && python -m pytest -q`; report only results from commands actually executed.
- Test fixtures use in-memory SQLite; they do not prove PostgreSQL integration.
- For local containers, use `docker compose config --quiet`, `docker compose build`, and `docker compose ps` as appropriate. PostgreSQL is internal to the Compose network and persists in the `postgres_data` named volume.

## Safety and change management

- Never read, print, copy, or package `.env`, `.aws`, credentials, tokens, passwords, private keys, or other secrets. Use `.env.example` only as a placeholder.
- Never run `docker compose down -v` or delete database records, volumes, or evidence without explicit approval.
- Do not use AWS APIs or Console, change IAM/network/security settings, create or alter cloud resources, or incur cloud costs without explicit approval.
- Preserve user changes. Do not stage, commit, push, merge, or create branches without explicit approval.
