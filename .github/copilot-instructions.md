# Copilot Instructions

## Project scope and structure

- Keep work within the approved Student Study Planner coursework scope; Milestone B is closed and immutable, and current work is Milestone C.
- The application uses Flask/Jinja2, SQLAlchemy, and PostgreSQL. Preserve the application factory, blueprint, model, and validation patterns; preserve current behavior and existing AWS resources.
- `app/` contains the application; `tests/` contains pytest tests; `submission/milestone-b/` contains the accepted, immutable Milestone B package; `submission/milestone-c/` is the current tracking workspace and belongs for new Milestone C evidence.
- `docs/project-specification.pdf` is the requirements source. Archived Milestone A, historical test records, and archived AWS audits/runbooks/diagrams are historical, not current-state proof; verify AWS state live before documenting it.
- Do not add unapproved features, dependencies, services, or change task behavior.

## Coding and verification

- Keep changes surgical, validate input server-side, and surface errors using existing patterns.
- Run `source .venv/bin/activate && python -m pytest -q`; report only results from commands actually executed.
- Test fixtures use in-memory SQLite; they do not prove PostgreSQL integration.
- For local containers, use `docker compose config --quiet`, `docker compose build`, and `docker compose ps` as appropriate. PostgreSQL is internal to the Compose network and persists in the `postgres_data` named volume.

## Safety and change management

- Never read, print, copy, or package `.env`, `.aws`, credentials, tokens, passwords, private keys, or other secrets. Use `.env.example` only as a placeholder.
- Never run `docker compose down -v` or delete database records, volumes, or evidence without explicit approval.
- Do not use AWS APIs or Console, run Docker/AWS commands that create, delete, or modify cloud resources, change IAM/network/security settings, or incur cloud costs without explicit approval.
- Preserve user changes. Do not stage, commit, push, merge, or create branches without explicit approval.
