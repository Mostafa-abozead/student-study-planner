# Student Study Planner — Project Status

**Status date:** 2026-12-13  
**Current scope:** Milestone B technical checkpoint only.

## Objective and architecture

Provide a server-rendered Flask/Jinja2 planner for coursework tasks, backed by SQLAlchemy and PostgreSQL. Locally, Compose runs a `web` Flask/Gunicorn service and a `db` PostgreSQL service. The database is reachable on the internal Compose network as `db:5432`, is not published to the host, and persists in the named `postgres_data` volume.

## Milestone B status

| Checkpoint item | Status | Evidence |
|---|---|---|
| Initial Dockerfile and two-service Compose setup | **Verified locally** | `docker compose config --quiet` and `docker compose build` passed on 2026-12-13. |
| Running local application and database | **Verified locally** | Both services were running and healthy; PostgreSQL had no host binding and the named volume was attached. |
| Database-backed endpoint | **Verified locally** | `/health` returned HTTP 200; `/tasks` and the existing updated task detail returned HTTP 200. |
| Small task vertical slice | **Verified** | UI screenshots show creation, edit, and list display; a fresh GET retrieved the updated task. The purported refresh image is a byte-identical duplicate of the update image and is not counted independently. |
| EC2/VPC setup evidence | **Screenshots present** | AWS console images show a custom VPC, subnet routes, EC2, Security Group, and Internet Gateway at capture time. No live AWS check was performed for this package. |
| Automated application tests | **Verified** | `source .venv/bin/activate && python -m pytest -q` — 30 passed. These tests use in-memory SQLite, not PostgreSQL integration. |

This is a Milestone B checkpoint, not a claim that all R1–R8 requirements or Milestone C are complete.

## Limitations and risks

- Current AWS application endpoint reachability is not verified.
- The captured Security Group allows HTTP/80 from all IPv4 addresses; HTTPS is not shown, and the application has no authentication.
- No EBS mount, snapshot, or restore evidence is included. S3 uploads/integration are not implemented.
- The AWS screenshots are point-in-time console evidence. The archived 2026-12-12 AWS audit reported a default-VPC-only environment; that historical result is kept separate from later screenshots.
- Two current UI image files have identical hashes; only the distinct screenshots and a fresh HTTP retrieval are counted as workflow evidence.

## Milestone C and optional work

Milestone C remains pending, including a verified EC2 application endpoint, IAM/access-control evidence, EBS persistence and recovery, S3 object/versioning evidence, repeatable AWS CLI operations, and operations/cost evidence. The optional AI Agent/MCP bonus is separate future scope and is not implemented or claimed.

## Next action

Review the contents of `submission/milestone-b/Student-Study-Planner-Milestone-B.zip` and submit it through the course-designated Milestone B channel. Any future claim about live AWS reachability or EBS/S3 behavior requires separate authorized evidence.
