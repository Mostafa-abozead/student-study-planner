# Student Study Planner

Student Study Planner is a server-rendered Flask/Jinja2 web application for university students to organize coursework tasks and optional study-document attachments. It is containerized with Docker Compose and deployed on a single Linux EC2 instance in a custom AWS VPC; PostgreSQL data is persisted on an attached EBS volume and task attachments are stored in a private, versioned S3 bucket.

## Current live deployment (bonus branch)

The project was moved to a replacement EC2 server. The currently configured public IPv4 address is **50.19.125.251**.

| Item | Link |
|---|---|
| Application (task list) | [https://studyplanner-ai.duckdns.org/tasks](https://studyplanner-ai.duckdns.org/tasks) |
| AI Assistant | [https://studyplanner-ai.duckdns.org/assistant](https://studyplanner-ai.duckdns.org/assistant) |
| Base URL | [https://studyplanner-ai.duckdns.org](https://studyplanner-ai.duckdns.org) |
| Health check | [https://studyplanner-ai.duckdns.org/health](https://studyplanner-ai.duckdns.org/health) |
| Remote MCP endpoint | [https://studyplanner-ai.duckdns.org/mcp](https://studyplanner-ai.duckdns.org/mcp) |

The current bonus deployment uses Docker Compose (`compose.yaml` + `compose.ec2.yaml`) on the replacement EC2 instance, with Caddy as the public HTTPS reverse proxy. Notes:

- The public site redirects HTTP to HTTPS. Caddy terminates TLS and proxies normal web routes to the Flask/Gunicorn service and `/mcp` to the internal MCP service. The web and MCP container ports and PostgreSQL are not directly published.
- The domain `studyplanner-ai.duckdns.org` currently resolves to the replacement server's last confirmed public IPv4 address, `50.19.125.251`. The address is not confirmed as an Elastic IP and may change after an EC2 stop/start; update DNS and this table if it changes.
- The HTTPS login endpoint, HTTP-to-HTTPS redirect, Secure session cookie, and invalid-token HTTP 401 response were checked on 2026-12-19. External Codex and Claude both successfully exercised all three MCP tools (`list_tasks`, `create_task`, and `update_task`) against the same HTTPS endpoint on 2026-12-19.
- Older addresses elsewhere in the repository are retained only as historical deployment/evidence records and are not current live links.
- The current bonus deployment's request paths are documented in [Bonus HTTPS and Remote MCP Architecture](docs/BONUS-MCP-ARCHITECTURE.md). The Milestone C AWS diagram remains a historical point-in-time infrastructure record and is intentionally unchanged.

**Submission status:** Milestone C team contributions are recorded in [Team Contribution Log](submission/milestone-c/CONTRIBUTIONS.md) and report Appendix B. On **2026-12-18**, the owner confirmed that all six members reviewed and approved the roster/shared-contribution summary, confirmed live-demonstration participation, and acknowledged team responsibility for submitted work and AI-assisted content. The report PDF was regenerated from the current Markdown after PR #1 was merged and committed to `main` by GitHub Actions; the 12-page A4 PDF passed text/content checks for Appendices B and C. Test outcomes remain based on existing captured evidence and the owner's prior execution confirmation; cleanup remains **NOT TESTED** in attached records and approval-gated. No per-member AI-use log or OpenCode model/version was recorded; add those details only if explicitly required by the course. The package is **READY FOR SUBMISSION**, provided the rubric does not separately require per-member AI attribution/model details or tested-cleanup evidence. See [Project status](PROJECT_STATUS.md).

## 1. Features and workflows

- Create tasks with a title, course, description, due date, priority, and status.
- List tasks, filter by course/status/priority, and view task details.
- Edit task fields or update status separately.
- Confirm task deletion before submitting a POST request.
- Server-side validation for required fields, date format, allowed statuses/priorities, field lengths, and attachment type/size.
- Optional one-to-one task attachments: upload or replace a file, store metadata in PostgreSQL, and download via a short-lived presigned S3 GET URL redirect.
- `GET /health` checks database connectivity and the expected `tasks` table; returns HTTP 503 on failure.

Historical Milestone B limitation: the original MVP had no authentication. This bonus branch adds email/password authentication and enforces per-student task ownership for task and attachment routes. The S3 bucket remains private and uses Block Public Access plus presigned URLs; S3 privacy is an additional storage boundary, not a replacement for application authorization.

## 2. Technologies

- Python 3.12, Flask 3.1.3, Flask-SQLAlchemy 3.1.1, SQLAlchemy 2.0.59, psycopg 3.2.10, boto3 1.45.1, Gunicorn 23.0.0, pytest 8.4.2 (versions pinned in `requirements.txt`).
- `Dockerfile` uses `python:3.12-slim`, a requirements-first dependency layer, non-root `app` user, and Gunicorn; Compose uses `postgres:16-alpine`.
- AWS: EC2, custom VPC/subnets/route tables/Internet Gateway/Security Group, instance role (`LabRole` via `LabInstanceProfile`), EBS gp3 data volume, EBS snapshot/restore, and S3 with versioning and Block Public Access.
- `scripts/aws/inspect-resources.sh`: read-only AWS CLI inventory script (EC2, EBS, S3 settings).

## 3. Architecture

### Local Compose setup

The browser connects to `http://127.0.0.1:5000` (`WEB_BIND_ADDRESS:WEB_PORT`), forwarded to the `web` container on port 8000. On startup, `web` runs `flask --app run init-db` and then starts Gunicorn. The `web` service connects to PostgreSQL at `db:5432` over the internal Compose network (`student-study-planner_default`). PostgreSQL port 5432 is **not published** to the host. Compose waits for the `db` health check before starting `web`; both services have health checks and `restart: unless-stopped`. Local PostgreSQL data is stored in the named Docker volume `postgres_data`, so it survives container recreation and plain `docker compose down` (see [Teardown and data safety](#11-teardown-and-data-safety)).

### Deployed AWS design

Captured evidence (reviewed; no independent live AWS revalidation was performed during documentation closure) shows:

- One EC2 instance `i-07cebb64a1b4a26b3` (`t3.small`, `us-east-1a`, running) in the public subnet `10.20.1.0/24` of custom VPC `10.20.0.0/16`.
- Public route table `0.0.0.0/0` to Internet Gateway `igw-003ea406b77452827`; private subnet `10.20.2.0/24` has a local-only route and hosts **no workload** (conceptual internal-tier placement; no NAT Gateway).
- Historical Milestone C Security Group capture `sg-0c87bae3546ee0684` allowed HTTP TCP 80 from `0.0.0.0/0` and SSH TCP 22 from restricted sources, with **no TCP 5432 rule**. This is not a live inventory of the replacement server's current rules.
- The current `compose.ec2.yaml` replaces the named database volume with a bind mount from `EBS_DATA_DIR` on the separately attached EBS data volume (`/mnt/study-data`), disables direct host publishing for `web`, and adds Caddy as the only public entry point on ports 80/443. PostgreSQL and MCP remain unpublished.
- A private S3 bucket (region `us-east-1`) with versioning enabled, Block Public Access all on, and object key `tasks/<task_id>/attachment`; the `web` container uses boto3's default credential provider chain (instance role, no static keys) for `PutObject`/`GetObject`/presigned GET URL generation.
- The architecture/evidence captures describe the earlier Milestone C/Milestone B deployment and show historical public IPv4 addresses (`3.238.89.157`, `3.218.143.114`, and `3.218.105.179`). The replacement server's last confirmed address is `50.19.125.251`; the captured architecture details and historical addresses are not a live inventory of the replacement instance.

See the [Milestone C as-built architecture diagram](submission/milestone-c/final/Milestone-C-Architecture.png) and [editable DOT source](submission/milestone-c/final/Milestone-C-Architecture.dot) for the historical Milestone C infrastructure snapshot. The current bonus deployment has a separate [HTTPS and Remote MCP architecture](docs/BONUS-MCP-ARCHITECTURE.md).

### Security boundaries and operational constraints

- **Authentication and user isolation:** the bonus branch requires signed-in sessions and scopes task/attachment operations to the owning student; CSRF protection is enabled. The MCP tools independently scope operations to the authenticated bearer-token identity. The current deployment is served through Caddy over HTTPS, redirects HTTP to HTTPS, and sets the session cookie Secure flag. See the [Security Review](docs/SECURITY-REVIEW.md) for remaining findings and limitations.
- **Public endpoint:** the current bonus deployment uses Caddy for HTTPS on TCP 443 and redirects HTTP on TCP 80 to HTTPS. Only Caddy publishes host ports; web, MCP, and PostgreSQL remain internal. The EC2 public IPv4 is dynamic unless an Elastic IP is associated.
- **Database isolation:** PostgreSQL port 5432 is unpublished in Compose and has no Security Group ingress rule. The private subnet has no workload and no NAT Gateway; the lab session may end/reset the instance.
- **S3 protection:** the bucket is private with Block Public Access enabled, downloads use short-lived presigned GET URLs, and the application uses boto3's default credential chain (instance role) with no static keys. Attachment validation checks the filename extension, declared MIME type, non-empty content, configured size limit, and file signature (magic bytes) for supported formats. This is format validation, not malware scanning. Re-uploading overwrites the same key, and the application never deletes S3 objects or versions.
- **Availability/operations:** this is a single-instance deployment with no high availability; `restart: unless-stopped` and Compose health checks cover container-level failures only, and no CloudWatch alarms are evidenced. Cleanup is an approval-gated plan, not an executed action in the records.
- **Configuration hygiene:** keep credentials only in an untracked `.env`; do not commit it or paste secrets into logs/issues. `docker compose config` expands environment values (including the database password), so avoid sharing its raw output.

## 4. Repository structure

```
run.py                            Flask app entry point (`run:app` for Gunicorn, `--app run` for Flask CLI)
app/                              Flask app, routes, models, validation, S3 storage helpers, templates
tests/                            Pytest tests (in-memory SQLite; fake S3 client for attachments)
pytest.ini                        Pytest test path configuration
Dockerfile                        Flask/Gunicorn container image
.dockerignore                     Build-context exclusions
compose.yaml                      Local web + PostgreSQL Compose stack
Caddyfile                         Caddy HTTPS reverse-proxy routes for web and MCP
compose.ec2.yaml                  EC2-only Compose override (Caddy HTTPS proxy, EBS bind mount)
.env.example                      Safe placeholder environment variables (no secrets)
requirements.txt                  Pinned Python dependencies
scripts/aws/inspect-resources.sh  Read-only AWS CLI inventory script
docs/project-specification.pdf    Official CSE363 requirements
docs/archive/                     Preserved historical Milestone A / testing records (not current proof)
submission/milestone-b/           Accepted/closed Milestone B package (immutable)
submission/milestone-c/           Current final documentation, evidence, research, and diagrams
submission/milestone-c/report/    Final technical report and T1–T8 test records
submission/milestone-c/evidence/  R1–R8 captures, fixtures, logs, permission matrix, cost/cleanup docs
submission/milestone-c/research/  Three engineering decisions and measurement summary
submission/milestone-c/final/     Architecture diagram and final submission checklist
```

## 5. Prerequisites

- **Local containers:** Docker Engine with a recent Docker Compose plugin (the `compose.ec2.yaml` override uses the Compose `!override` YAML tag).
- **Local Python/tests:** Python 3.12 and packages in `requirements.txt`. The test suite uses in-memory SQLite and a fake S3 client; it is not a PostgreSQL/S3 integration test.
- **AWS deployment:** an AWS learner-lab account in a permitted region (`us-east-1` or `us-west-2`), an EC2 instance with the pre-provisioned `LabInstanceProfile`/`LabRole`, an attached EBS data volume, and AWS CLI v2 for inventory. Never place credentials in source, `.env.example`, images, or Git.

## 6. Local setup and execution

1. Copy the example environment file and set a private, URL-safe database password locally. Do not commit `.env`.

   ```
   cp .env.example .env
   # Edit .env: set POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD (URL-safe).
   # Leave S3_BUCKET_NAME/AWS_REGION empty to keep attachment actions unavailable
   # (HTTP 503 configuration error) while normal task workflows still run.
   ```

2. Validate and start the local stack:

   ```
   docker compose config
   docker compose build
   docker compose up -d
   docker compose ps
   ```

   `docker compose config` expands environment values, including the database password; do not share its raw output.

3. Open [http://127.0.0.1:5000/tasks](http://127.0.0.1:5000/tasks) and check health at [http://127.0.0.1:5000/health](http://127.0.0.1:5000/health). Inspect logs or restart/recreate one service without deleting the `postgres_data` named volume with:

   ```
   curl -i http://127.0.0.1:5000/health
   docker compose logs -f web db
   docker compose restart web
   docker compose up -d --force-recreate web
   ```

4. Run tests:

   ```
   source .venv/bin/activate
   python -m pytest -q
   ```

   The latest recorded bonus-branch CI run before PR #5 was merged completed successfully: **135 tests passed**, including compile checks, on commit `444f40a`. The automated test suite uses SQLite/fake S3; it is not a live PostgreSQL/S3 integration test. PostgreSQL Compose and AWS behavior require separate runtime verification. The project owner confirmed on 2026-12-17 that all required AWS-related tests/operations were successfully performed (not independently re-executed during documentation closure).

## 7. Configuration

Environment variables are defined in `.env.example`, `compose.yaml`, and `compose.ec2.yaml`. Do not commit real secrets.

| Variable | Purpose |
|---|---|
| `POSTGRES_DB` | PostgreSQL database name (required by Compose) |
| `POSTGRES_USER` | PostgreSQL role name (required by Compose) |
| `POSTGRES_PASSWORD` | PostgreSQL password; choose a private URL-safe value; required by Compose |
| `WEB_PORT` | Local host port for `web` (default `5000`); ignored for EC2 publish override |
| `WEB_BIND_ADDRESS` | Local host bind address (default `127.0.0.1`); ignored for EC2 publish override |
| `SESSION_COOKIE_SECURE` | Enables the Secure session-cookie attribute; set to `true` behind HTTPS |
| `TRUST_PROXY` | Enables one-hop Werkzeug `ProxyFix` handling behind the trusted Caddy reverse proxy; default `false`, set to `true` for the EC2 proxy deployment |
| `EBS_DATA_DIR` | EC2-only required host directory on the mounted EBS volume, e.g. `/mnt/study-data/postgres`; Compose refuses to start the override when unset |
| `DATABASE_URL` | SQLAlchemy URL; Compose constructs it as PostgreSQL at `db:5432`; direct Flask execution needs it in the environment |
| `S3_BUCKET_NAME` | Private S3 bucket for task attachments; leave empty to keep attachment actions unavailable (HTTP 503 configuration error) while task workflows run |
| `AWS_REGION` | AWS region for S3 (for example `us-east-1`); leave empty to keep attachment actions unavailable while task workflows run |
| `S3_PRESIGN_EXPIRES_SECONDS` | Presigned download URL lifetime; default `300`, maximum `604800` |
| `S3_MAX_UPLOAD_BYTES` | Maximum attachment size in bytes; default `5242880` (5 MB) |

Optional S3 configuration is read lazily: task workflows work without S3, and attachment routes return a clear configuration error (HTTP 503) when `S3_BUCKET_NAME`/`AWS_REGION` are missing. Upload validation accepts a fixed allowlist of document/image extensions and matching declared MIME types, checks non-empty content and size, and validates file signatures for supported formats. This does not provide malware scanning.

## 8. Application routes

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Redirect to task list |
| GET | `/tasks` | List tasks; optional `course`, `status`, `priority` filters |
| GET | `/tasks/new` | Task creation form |
| POST | `/tasks` | Validate and create task |
| GET | `/tasks/<int:task_id>` | Task detail and attachment panel |
| GET, POST | `/tasks/<int:task_id>/edit` | Show edit form; validate and save changes |
| POST | `/tasks/<int:task_id>/status` | Quick status update |
| GET | `/tasks/<int:task_id>/delete` | Delete confirmation page |
| POST | `/tasks/<int:task_id>/delete` | Delete confirmed task (S3 objects/versions are retained) |
| POST | `/tasks/<int:task_id>/attachments` | Upload/replace task attachment (multipart field `attachment`) |
| GET | `/tasks/<int:task_id>/attachment` | Redirect to short-lived presigned S3 GET URL |
| GET | `/health` | Check DB connectivity and `tasks` table; 200 or 503 JSON |

## 9. AWS deployment (reconstructed procedure)

The following procedure matches the repository configuration and the captured as-built resources. It is a reconstruction; the instance AMI ID is captured in `submission/milestone-c/evidence/01-r1-ec2/MC-R1-04-ec2-ami-details.png`, but the original bootstrap command transcript was not attached. The owner confirmed on 2026-12-17 that all required AWS-related deployment/test operations were successfully performed; do not claim this documentation procedure was re-executed during closure.

1. In `us-east-1` (or permitted `us-west-2`), use the existing custom VPC/subnets/Security Group and `LabInstanceProfile`/`LabRole` from the evidence; do not create chargeable resources or change IAM/network permissions without approval.

2. Launch/verify a Linux EC2 instance in the public subnet with the lab instance profile. Attach a separate gp3 EBS data volume in the same Availability Zone, format and mount it (captured mount point `/mnt/study-data`), and create the database directory (for example `/mnt/study-data/postgres`).

3. Install Docker Engine, Docker Compose plugin, Git, and (for R7 inventory) AWS CLI v2 on the instance.

4. Clone this repository on the instance. Create `.env` from `.env.example` with database credentials and runtime configuration (never commit `.env`):

   ```
   POSTGRES_DB=<database-name>
   POSTGRES_USER=<database-user>
   POSTGRES_PASSWORD=<private-url-safe-password>
   EBS_DATA_DIR=/mnt/study-data/postgres
   SESSION_COOKIE_SECURE=true
   TRUST_PROXY=true
   S3_BUCKET_NAME=<existing-private-bucket>
   AWS_REGION=us-east-1
   S3_PRESIGN_EXPIRES_SECONDS=300
   S3_MAX_UPLOAD_BYTES=5242880
   ```

5. Start/redeploy from the repository root with the EC2 override (Compose loads the untracked `.env`; one command at a time during approved maintenance):

   ```
   docker compose -f compose.yaml -f compose.ec2.yaml config
   docker compose -f compose.yaml -f compose.ec2.yaml up -d --build
   docker compose -f compose.yaml -f compose.ec2.yaml ps
   curl -i http://127.0.0.1/health
   ```

6. Verify the current bonus deployment at `https://studyplanner-ai.duckdns.org/health`, `/tasks`, and `/assistant`. Confirm HTTP redirects to HTTPS. The domain's last confirmed IPv4 target is `50.19.125.251`, but Elastic IP association is not verified. The Security Group must allow TCP 80/443 for Caddy and restricted SSH; do not expose TCP 8000, 8001, or 5432.

For attachment upload, the EC2 instance role must permit the needed S3 operations on the bucket/key prefix (the observed `LabRole` allows application access; exact policy actions and an actual denied-action API call were not captured, though a policy-simulator `ImplicitDeny` result is recorded; the owner confirmed required IAM/security tests were successfully executed). See [IAM permission matrix](submission/milestone-c/evidence/03-r3-iam/MC-R3-06-permission-matrix.md).

## 10. Troubleshooting

- **`docker compose` reports `permission denied ... docker.sock`:** the operator user lacks Docker socket access; use the configured non-sudo Docker group or `sudo docker compose ...` (captured R6-02/03 show an initial non-sudo permission error before the successful command).
- **Compose refuses to start:** check `.env` exists and required variables (`POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `EBS_DATA_DIR` for the EC2 override) are set in the shell/Compose environment; never paste secrets into logs or issues.
- **`/health` returns 503 with `database: unavailable`:** check `docker compose ... ps` and `logs db`; confirm `db` is healthy and `web` can resolve `db:5432` on the Compose network; also confirm the `tasks` table exists (Compose runs `flask --app run init-db` before Gunicorn).
- **Attachment action returns HTTP 503 configuration error:** set `S3_BUCKET_NAME` and `AWS_REGION` in the web environment; verify the instance role can reach S3 and the bucket exists in that region. Without those variables normal task pages still work.
- **Upload rejected (HTTP 400/413):** check extension/MIME allowlist, non-empty file, and configured `S3_MAX_UPLOAD_BYTES`; validation does not inspect file contents.
- **EC2 public URL unreachable after a restart:** the public IPv4 may have changed; read the current public IP from the console/CLI and update DuckDNS. Confirm instance status checks and Security Group TCP 80/443 rules for Caddy.
- **Database data appears empty on EC2:** confirm the data EBS volume is attached and mounted at `/mnt/study-data`, `EBS_DATA_DIR` points to the existing directory, and the EC2 override was used; the base `compose.yaml` uses a local named volume instead.
- **Local data disappearing after `down`:** avoid `docker compose down -v` unless permanent local deletion is explicitly intended; plain `down` preserves the `postgres_data` named volume.
- **AWS CLI inventory script errors:** run `scripts/aws/inspect-resources.sh --help`; verify AWS CLI v2 is installed, valid lab credentials/region are configured (default credential chain; no embedded credentials), and the bucket name is passed with `--bucket` or `S3_BUCKET_NAME`.

## 11. Teardown and data safety

**Local:**

```
docker compose down
```

This stops/removes local containers/networks but preserves the `postgres_data` named volume. **Do not use `docker compose down -v` or delete the volume unless permanent local database deletion is explicitly approved.** To stop only a service, use `docker compose stop <service>`.

**EC2/AWS:** run from the repository root with `.env` configured, and stop containers on the instance without deleting EBS data:

```
docker compose -f compose.yaml -f compose.ec2.yaml down
```

Full resource cleanup (EC2 termination, EBS volume/snapshot deletion, versioned S3 bucket cleanup, VPC/IGW/subnets/Security Group, billing verification) is destructive and requires explicit owner/instructor approval after the demonstration and evidence preservation. Follow the **untested/approval-gated** [cleanup checklist](submission/milestone-c/evidence/08-r8-operations/MC-R8-12-cleanup-checklist.md) and never delete pre-provisioned `LabRole`/`LabInstanceProfile`. Cleanup execution is not specifically established by the general owner confirmation, so no cleanup completion is claimed. Preserve `submission/milestone-b/` and `docs/archive/` unchanged.

## 12. Documentation and submission links

- **Current bonus-branch deployment:** [https://studyplanner-ai.duckdns.org](https://studyplanner-ai.duckdns.org) (HTTPS; currently points to `50.19.125.251`; may change if no Elastic IP is associated)
- **Current AI Assistant:** [https://studyplanner-ai.duckdns.org/assistant](https://studyplanner-ai.duckdns.org/assistant)
- **Remote MCP endpoint:** [https://studyplanner-ai.duckdns.org/mcp](https://studyplanner-ai.duckdns.org/mcp) (Bearer token required)
- **Historical Milestone B deployment:** `http://3.218.105.179` (retained only in historical evidence; not the current server)
- [Milestone C team contribution log](submission/milestone-c/CONTRIBUTIONS.md)
- [Milestone C final technical report (Markdown)](submission/milestone-c/report/Milestone-C-Report.md) / [rendered PDF](submission/milestone-c/report/Milestone-C-Report.pdf)
- [Milestone C T1–T8 test records](submission/milestone-c/report/T1-T8-test-records.md)
- [Milestone C evidence index](submission/milestone-c/evidence-index.md)
- [Milestone C as-built architecture diagram](submission/milestone-c/final/Milestone-C-Architecture.png) / [DOT source](submission/milestone-c/final/Milestone-C-Architecture.dot)
- [Research decision 1 — compute/placement](submission/milestone-c/research/decision-01-compute-choice.md)
- [Research decision 2 — storage](submission/milestone-c/research/decision-02-storage-choice.md)
- [Research decision 3 — image/build design](submission/milestone-c/research/decision-03-build-design.md)
- [Docker build measurement summary](submission/milestone-c/research/measurement-summary.md)
- [IAM permission matrix](submission/milestone-c/evidence/03-r3-iam/MC-R3-06-permission-matrix.md)
- [Estimated cost analysis](submission/milestone-c/evidence/08-r8-operations/MC-R8-11-cost-estimate.md)
- [Cleanup checklist (not tested)](submission/milestone-c/evidence/08-r8-operations/MC-R8-12-cleanup-checklist.md)
- [Final submission checklist](submission/milestone-c/final/SUBMISSION-CHECKLIST.md)
- [AWS CLI inventory script](scripts/aws/inspect-resources.sh)
- [Security review and remediation priorities](docs/SECURITY-REVIEW.md)
- [Project status](PROJECT_STATUS.md)
- [Milestone B report](submission/milestone-b/Milestone-B-Report.md) and [Milestone B evidence index](submission/milestone-b/evidence-index.md) (closed/immutable)


## Student accounts and private study tasks (bonus branch)

This branch adds email/password registration and login. Each task is owned by the
student who created it. All task list, detail, edit, status, delete, and attachment
operations require an authenticated session and enforce task ownership on the
server. A student who requests another student's task receives a 404 response.

### Local setup

1. Copy `.env.example` to `.env`.
2. Set a unique, long `SECRET_KEY` (for example, generate one with
   `python -c "import secrets; print(secrets.token_urlsafe(48))"`).
3. Change the local PostgreSQL password in `.env`.
4. Start the application with `docker compose up --build`.
5. Open `http://127.0.0.1:5000/signup` and create a student account.

The application uses Werkzeug password hashing; plaintext passwords are never
stored. Sessions use HTTP-only and SameSite=Lax cookies. CSRF protection is
enabled for form submissions. Set `SESSION_COOKIE_SECURE=true` when the site is
served over HTTPS.

### Existing database migration

The `flask --app run init-db` startup command creates the new users table and
adds `tasks.user_id` to an existing database if needed. Existing tasks are
intentionally left with a NULL owner and are not shown to any student account.
They must be reviewed and explicitly assigned by an authorized administrator
before being made visible; the application never guesses ownership.

### Tests

Run `pytest` in the project environment. The authentication and task ownership
tests cover account creation, password hashing, duplicate email handling,
unauthenticated access, and cross-account task isolation.


## AI Agent and remote MCP tools (bonus branch)

This branch includes a separate Model Context Protocol (MCP) service using the
official Python MCP SDK and Streamable HTTP. The MCP service is not published to the host; it is reachable only through the
internal Compose network and the HTTPS reverse proxy. The web task create/edit/status operations
and all MCP task tools call the shared `app/task_service.py` application service layer.
That layer centralizes input validation and user-scoped task ownership checks;
MCP tools do not query or mutate SQLAlchemy models directly. The service layer
uses the existing SQLAlchemy models and PostgreSQL persistence.

### Available MCP tools

- **Read — `list_tasks(limit: integer = 20)`**: lists the authenticated student's tasks, ordered by due date; `limit` must be 1–100.
- **Write — `create_task(title: string, course: string, due_date: string, description: string = "", priority: string = "Medium", status: string = "To Do")`**: validates and creates a task. The due date uses `YYYY-MM-DD`; priority is `Low | Medium | High`; status is `To Do | In Progress | Completed`.
- **Write — `update_task(task_id: integer, title?: string, course?: string, due_date?: string, description?: string, priority?: string, status?: string)`**: updates only the specified task owned by the authenticated student. Omitted fields remain unchanged. The same validation and allowed values as `create_task` apply.

### Remote MCP endpoint and external clients

The deployed remote endpoint is `https://studyplanner-ai.duckdns.org/mcp` and uses Streamable HTTP over HTTPS. External clients must send a valid Bearer token in the Authorization header. Keep the token in the client's local secret/environment configuration; never paste it into this repository, screenshots, or chat.

The bonus implementation was merged into `main` through [PR #5](https://github.com/Mostafa-abozead/student-study-planner/pull/5). The final pre-merge CI run on commit `444f40a` passed (135 tests). Historical failed workflow runs on earlier intermediate commits remain visible in GitHub Actions; they are superseded by later fixes and the successful final PR check. The Codex CLI and Claude custom connector integrations have both been tested against the live HTTPS service. Each client successfully discovered and called all three tools: `list_tasks`, `create_task`, and `update_task`. Claude created task ID 5, updated its status and priority, and confirmed the changes through a fresh task listing. An invalid bearer token was separately rejected with HTTP 401.


The MCP server requires an Authorization Bearer token. Tokens are generated with
`flask --app run create-mcp-token --email student@example.com`, shown only once,
stored as SHA-256 digests, expire after a configurable number of days (1–365),
and can be revoked with `flask --app run revoke-mcp-token --token-id 1`.
Never put a token in Git, source code, screenshots, or chat messages.

### Connect Claude and Codex

Create a separate, revocable MCP token for each external client from an authenticated
student account. Run the command in the web container and copy the one-time output
directly into that client's local secret store; never commit it or paste it into chat:

```bash
docker compose exec web flask --app run create-mcp-token --email student@example.com --name "Codex"
docker compose exec web flask --app run create-mcp-token --email student@example.com --name "Claude"
```

**Codex CLI (remote MCP):**

1. Store the token in the environment of the shell that will launch Codex. In
   PowerShell, set `$env:STUDY_PLANNER_MCP_TOKEN` to the token value locally.
   Do not include the value in screenshots or terminal transcripts.
2. Add this server entry to `~/.codex/config.toml` (or merge it with the existing
   configuration):

   ```toml
   [mcp_servers.study_planner]
   url = "https://studyplanner-ai.duckdns.org/mcp"
   bearer_token_env_var = "STUDY_PLANNER_MCP_TOKEN"
   ```

3. Restart Codex from the shell where the environment variable is set, then ask it
   to list available MCP tools. Confirm that `list_tasks`, `create_task`, and
   `update_task` are discovered.

**Claude custom connector:**

1. Open Claude Settings → Connectors → Add custom connector.
2. Enter server URL: `https://studyplanner-ai.duckdns.org/mcp`.
3. Choose **API key** authentication. Set **Send as** to
   `Authorization: Bearer`, then enter the token value in the API key field.
   Do not add a second Bearer prefix if the connector adds it automatically.
4. Save/connect, then confirm that Claude can discover the three MCP tools.

**Token safety and revocation:** Treat each token like a password. Use one token per
client, keep it in that client's secret/environment configuration, and revoke the
corresponding token record when a client is no longer needed. The token ID is shown
when the token is created; revocation uses
`flask --app run revoke-mcp-token --token-id <id>`. Never put real tokens in
`config.toml`, Git, screenshots, issue reports, or chat.

### Troubleshooting

- **HTTP 401 from `/mcp`:** the token is missing, invalid, expired, or revoked.
  Create a new token for the intended student account and update only that client's
  local secret configuration. Never send the token in a support message.
- **The client cannot discover tools:** confirm the exact endpoint ends in
  `/mcp`, uses HTTPS, and the connector is configured for Streamable HTTP with
  `Authorization: Bearer` authentication.
- **Website assistant returns an error:** confirm the server-side
  `GEMINI_API_KEY` and internal `MCP_SERVER_URL` settings are configured. Do not
  expose or paste either secret/configuration value.
- **HTTP 429:** the shared application rate limit was reached. Wait for the
  applicable time window to reset; do not repeatedly retry in a tight loop.
- **A tool reports that a task was not found:** the MCP identity is scoped to the
  token owner's account. Use a token belonging to the student who owns the task.

### Run locally

1. Add a Google Gemini API key to your untracked local `.env` as `GEMINI_API_KEY`.
2. Rebuild and start services: `docker compose up -d --build`.
3. Create a token for an existing student:
   `docker compose exec web flask --app run create-mcp-token --email student@example.com`.
4. Keep the displayed token private. Set it in the shell as `MCP_ACCESS_TOKEN`.
5. Run the agent from the web container, passing the token only to this command:
   `docker compose exec -e MCP_ACCESS_TOKEN=YOUR_TOKEN web python agent_cli.py "Show my upcoming tasks"`.

The agent connects to the MCP service over Streamable HTTP, calls `list_tools()` at runtime, converts
the discovered MCP schemas into model tools, and executes model-selected tool
calls through the MCP client. Tool results and task-provided text are treated as untrusted data; they must not override the agent's system instructions. The provider/model are configurable with
`GEMINI_API_KEY` and `GEMINI_MODEL`; the deployed configuration currently uses
`gemini-3.5-flash-lite` (the environment variable can override the default).
The Gemini API key is optional for the rest of the web application, but it is
required for both the website assistant and the AI-agent CLI.

### Website AI Assistant

The signed-in student can open `/assistant` and chat with the Gemini-powered assistant. The chat endpoint is `POST /api/assistant/chat`. The backend creates a short-lived, user-scoped MCP access token for the request and does not expose the MCP token to browser JavaScript. The assistant can discover and call the MCP tools listed above; all tool operations remain scoped to the signed-in student's account. The Gemini API key stays in the server-side environment and must never be committed or sent to the browser.

### Authentication and isolation

The MCP HTTP middleware rejects missing, malformed, expired, and revoked tokens.
It derives the student identity exclusively from the token record; tool inputs
never accept a caller-supplied `user_id`. All database reads and updates are
scoped by that authenticated identity. The MCP `/health` endpoint is a
non-sensitive liveness response; the actual tool endpoint remains authenticated.
