# Student Study Planner — Project Status

**Status date:** 2026-12-16
**Current phase:** Milestone C
**Current task:** Tracking-documentation reconciliation — update `PROJECT_STATUS.md`, `submission/milestone-c/evidence-index.md`, and `AGENTS.md` to match the current repository/evidence state (documentation only; awaiting review)
**Next task:** Work the ordered final-documentation roadmap below; capture the remaining requirement evidence and test records, then write the final report and package

## Milestone status

| Milestone | Status | Notes |
|---|---|---|
| Milestone A | Archived | Historical records are preserved under `docs/archive/milestone-a/` and are not current-state evidence. |
| Milestone B | **CLOSED — accepted by owner** | The accepted package is preserved under `submission/milestone-b/` and must remain unchanged. |
| Milestone C | **IN PROGRESS** | Tracking workspace under `submission/milestone-c/`. Implementation and captured evidence exist for R5–R8; nothing is marked `VERIFIED_AND_RECORDED`, and final deliverables are still pending. |

Milestone B is closed and immutable. Do not rebuild, replace, or refactor working application or AWS components. New Milestone C evidence belongs under `submission/milestone-c/`.

## Verified repository state (updated 2026-12-16)

This section records independently verified repository artifacts only (file presence, Git tracking, code/configuration inspection). It does not claim runtime acceptance.

- **S3 task attachments (R5) are implemented in the repository:**
  - `app/storage.py` contains boto3 S3 helpers using the default credential provider chain (no static keys); `PutObject`/`GetObject` only, plus presigned GET URL generation; no S3 delete calls.
  - `app/models.py` defines one-to-one `TaskAttachment` metadata (`task_attachments` table: task FK, object key, original filename, content type, size, timestamps).
  - `app/routes.py` exposes `POST /tasks/<int:task_id>/attachments` and `GET /tasks/<int:task_id>/attachment`; upload validates sanitized filename extension and client-declared MIME type against a fixed allowlist, defaults to a 5 MB limit, writes key `tasks/<task_id>/attachment`, and records metadata; download redirects to a short-lived presigned GET URL (300 s default, 604800 s maximum); task deletion removes metadata only.
  - S3 configuration is optional at startup; existing task workflows run when `S3_BUCKET_NAME`/`AWS_REGION` are unset, and attachment actions report a clear configuration error.
  - `compose.yaml` passes `S3_BUCKET_NAME`, `AWS_REGION`, `S3_PRESIGN_EXPIRES_SECONDS`, and `S3_MAX_UPLOAD_BYTES` to `web`; `.env.example` documents them; `requirements.txt` includes `boto3==1.45.1`.
  - `tests/test_attachments.py` exists with 32 tests using a fake S3 client (unit-level; not run as part of this documentation update, and SQLite is not PostgreSQL integration evidence).
  - No application authentication exists; anyone who can reach a task detail page can access that task's attachment actions.
- **R6 Docker:** `Dockerfile` and Compose already contain the tracked improvements: `python:3.12-slim` base, requirements-first dependency layer, non-root `app` user, Gunicorn 2 workers, `/health` health check, `restart: unless-stopped`, unpublished PostgreSQL port 5432, `postgres_data` named volume, and `compose.ec2.yaml` override (EBS bind mount from `EBS_DATA_DIR`, host port 80 using `!override`).
- **R7 AWS CLI:** `scripts/aws/inspect-resources.sh` exists (tracked, executable, read-only) with help text, argument validation, safe error handling, and EC2 instance, EBS volume/snapshot, and S3 versioning/Block Public Access operations using the default credential chain.
- **Evidence files present:** R1–R8 folders contain PNG captures plus `MC-R6-01-docker-build-measurement.txt`; C2.2 design note and C1.1 blocker record exist; `s3-test-v1.txt` and `s3-test-v2.txt` are upload test fixtures, not results.
- **Untracked local files:** nine R6 PNGs in `submission/milestone-c/evidence/06-r6-docker/` (`MC-R6-02` through `MC-R6-10`) and nine R8 PNGs in `submission/milestone-c/evidence/08-r8-operations/` (`MC-R8-01` through `MC-R8-09`) are currently untracked. `MC-R6-01` is tracked in commit `d0166ee`. These untracked files must be reviewed and either committed/packaged or otherwise handled before final submission.
- **R8 captures (untracked, pending review):** `MC-R8-01-ec2-status-checks.png` (inspected: EC2 instance status `running`/`ok`), `MC-R8-02-cloudwatch-cpu-metrics.png`, `MC-R8-03-docker-runtime-metrics.png`, `MC-R8-04-compose-health-status.png`, `MC-R8-05-ebs-cost-inventory.png`, `MC-R8-06-ebs-snapshot-inventory.png`, `MC-R8-07-s3-versioning-status.png`, `MC-R8-08-s3-block-public-access.png`, `MC-R8-09-s3-storage-inventory.png`; content of files not opened is inferred from filenames. No R8 cost estimate or cleanup checklist file exists.

## Objective and actual architecture

The application is a server-rendered Flask/Jinja2 coursework task planner backed by SQLAlchemy and PostgreSQL. Supported task workflows are create, list, filter (course/status/priority), retrieve, edit, status-update, and confirm-then-POST-delete; task detail pages also support optional S3 task-attachment upload and download. Task fields are title, course, description, due date, priority, and status. The application has no authentication.

S3 attachment behavior (verified in repository code):

- One-to-one attachment metadata lives in PostgreSQL (`TaskAttachment`); file bytes live in the configured S3 bucket at stable key `tasks/<task_id>/attachment`.
- Replacing an attachment overwrites the same S3 key, so S3 versioning retains prior object versions; the application never deletes S3 objects or versions.
- Download uses a short-lived presigned GET URL redirect (default 300 seconds; configurable up to 604800).
- S3 configuration is optional; without `S3_BUCKET_NAME` and `AWS_REGION` the rest of the app still runs.

Local Docker architecture:

- `web`: built from the project `Dockerfile` (`python:3.12-slim`, dependency installation before application copy, non-root `app` user, Gunicorn with 2 workers, internal port 8000). Local Compose publishes it to `127.0.0.1:${WEB_PORT:-5000}` and defines an HTTP `/health` health check.
- `db`: `postgres:16-alpine` with a `pg_isready` health check, `restart: unless-stopped`, and PostgreSQL data in the named `postgres_data` volume. Port 5432 is not published to the host; `web` reaches it as `db:5432` over the internal Compose network and waits for `db` to become healthy.
- `compose.ec2.yaml`: EC2-only override that replaces the named database volume with a bind mount from `${EBS_DATA_DIR}` (the separately mounted EBS data location) and publishes `web` on host port 80. Its presence is configuration only and does not prove a deployed EC2 state.

## R1–R8 status

Status values follow `submission/milestone-c/evidence-index.md`: `PENDING_REVALIDATION`, `PENDING_IMPLEMENTATION`, `PENDING_CAPTURE`, `CAPTURED_PENDING_REVIEW`, `VERIFIED_AND_RECORDED`. No Milestone C item is currently `VERIFIED_AND_RECORDED`; captured evidence and operator-reported runtime results are pending review.

| Requirement | Verified repository status | Evidence status | Missing / next evidence |
|---|---|---|---|
| R1 — EC2 | No code dependency. | `CAPTURED_PENDING_REVIEW`: `MC-R1-01-ec2-instance-details.png` (inspected: instance `i-07cebb64a1b4a26b3` running, `t3.small`, `us-east-1a`, `LabRole`, 3/3 checks), `MC-R1-02-ec2-status-checks.png`, `MC-R1-03-public-app-health.png` (all tracked). | No public task-workflow capture (`MC-R1-04` never captured); bootstrap/server steps and AMI/instance-type rationale still to document in report/test record. |
| R2 — VPC/network | No code dependency. | `CAPTURED_PENDING_REVIEW`: `MC-R2-01-vpc-details.png`, `MC-R2-02-subnets.png`, `MC-R2-02-subnets2.png`, `MC-R2-03-route-tables.png`, `MC-R2-03-route-tables2.png`, `MC-R2-04-security-group.png` (all tracked). Show VPC, public `10.20.1.0/24` + IGW route, private `10.20.2.0/24` + local-only route, SG with SSH/HTTP and no 5432. | **Blocked-path tests absent:** no allowed-HTTP, blocked-DB, or blocked-SSH test records. |
| R3 — IAM | No code dependency. | `CAPTURED_PENDING_REVIEW`, weak: `MC-R3-01-instance-role.png`, `MC-R3-02-role-permissions.png`, `MC-R3-03-policy-details.png` (tracked). `MC-R3-01` and `MC-R3-02` are byte-identical, and `MC-R3-03` shows the global IAM policy list rather than role policy details. | No STS identity record, no allowed/denied action evidence, no permission matrix; replace/relabel duplicate and mislabeled captures. |
| R4 — EBS | No code dependency; `compose.ec2.yaml` supplies the EBS bind-mount override. | `CAPTURED_PENDING_REVIEW`: `MC-R4-01-original-volume.png`, `MC-R4-02-snapshot-completed.png`, `MC-R4-03-restored-volume.png`, `MC-R4-04-restore-mount.png`, `MC-R4-05-database-restore.png` (tracked). | EC2 stop/start persistence not captured; container-recreation persistence exists only under R6 (`MC-R6-07`); storage-layer explanation pending report. |
| R5 — S3 | **Implemented** in `app/storage.py`, `app/models.py`, `app/routes.py` (attachment routes), templates, compose env passthrough, `.env.example`, `requirements.txt`, and `tests/test_attachments.py` (32 unit tests; not rerun here). | `CAPTURED_PENDING_REVIEW`: `MC-R5-01-s3-bucket-created.png`, `MC-R5-02-s3-versioning-enabled.png`, `MC-R5-03-s3-block-public-access.png`, `MC-R5-05-s3-upload-success.png`, `MC-R5-06-s3-download-success.png`, `MC-R5-07-s3-version-history.png` (tracked); `s3-test-v1.txt`/`s3-test-v2.txt` are upload test fixtures, not results. | No `MC-R5-04` file; no dedicated restricted/direct-access denial evidence; no explicit presigned-URL capture/record; test record and report integration pending. |
| R6 — Docker | Dockerfile/Compose improvements already implemented (see verified state above); no Docker changes made by tracking update. | `MC-R6-01-docker-build-measurement.txt` tracked (`d0166ee`); `MC-R6-02-compose-health.png`, `MC-R6-03-non-root-user.png`, `MC-R6-04-ebs-bind-mount.png`, `MC-R6-05-compose-network.png`, `MC-R6-06-service-logs.png`, `MC-R6-07-db-recreation-persistence.png`, `MC-R6-08-failure-detection.png`, `MC-R6-09-service-recovery.png`, `MC-R6-10-health-after-recovery.png` are **untracked local files**. | Clean deployment from the documented repository not captured; no image-size comparison; report explanation and test record pending. `MC-R6-01` records 303.49 s vs 1.99 s repeated build and explicitly notes it is not a cold-cache controlled benchmark. |
| R7 — AWS CLI | **Script implemented:** `scripts/aws/inspect-resources.sh` (tracked, read-only, help/validation/error handling; EC2/EBS/S3 operations). | `CAPTURED_PENDING_REVIEW`: `MC-R7-01-aws-cli-help.png`, `MC-R7-02-ec2-inventory.png`, `MC-R7-03-ebs-inventory.png`, `MC-R7-04-s3-configuration.png` (tracked). | CLI-versus-Console advantage/limitation explanation and test record pending. |
| R8 — Operations | No consolidated operations package; cost estimate/cleanup checklist not written. | `CAPTURED_PENDING_REVIEW`: `MC-R8-01-ec2-status-checks.png` (inspected: `running`/`ok`), `MC-R8-02-cloudwatch-cpu-metrics.png`, `MC-R8-03-docker-runtime-metrics.png`, `MC-R8-04-compose-health-status.png`, `MC-R8-05-ebs-cost-inventory.png`, `MC-R8-06-ebs-snapshot-inventory.png`, `MC-R8-07-s3-versioning-status.png`, `MC-R8-08-s3-block-public-access.png`, `MC-R8-09-s3-storage-inventory.png` — all **untracked local files**. | No cost-estimate table, no tested cleanup checklist, no failure diagnosis/recovery record with pass/fail, and no consolidated R8 test record; untracked captures pending review. |

Public IP note: captured screenshots show different EC2 public IPv4 addresses for the same instance (`3.238.89.157` in R1/R5/R6-02/R6-03/R7 and `3.218.143.114` in R6-04). Public IPv4 addresses can change after an EC2 stop/start; do not treat any single address as permanent.

## Provenance and review limits

- **Independently verified:** repository files, Git tracking status, code/configuration contents, script presence/permissions, and file checksums (for example, duplicate `MC-R3-01`/`MC-R3-02`).
- **Captured evidence pending review:** screenshots and measurement artifacts exist; captures not opened during reconciliation have content inferred from filename only. Runtime claims have not been independently accepted, and screenshots alone do not establish test PASS.
- **Operator-reported runtime results:** results shown in screenshots (console/EC2-host sessions) were reported by the operator; this tracking update did not rerun them.
- **Local AWS CLI blocker:** C1.1's local read-only `aws sts get-caller-identity --region us-east-1` failed with `NoCredentials` (exit 253), recorded in `submission/milestone-c/evidence/00-baseline/C1.1-aws-readonly-inventory.md`. Later R1–R7 captures exist, but no independent live AWS revalidation was performed in this documentation update. Archived AWS descriptions, audits, runbooks, and screenshots remain historical, not current-state proof.

## Test-case status (T1–T8)

No test is marked PASS. No T1–T8 test-record file exists yet; every record still needs goal, input/steps, expected output, actual result, pass/fail outcome, date, and evidence reference.

| Test | Status | Missing evidence / note |
|---|---|---|
| T1 — Reachability | `CAPTURED_PENDING_REVIEW` | `MC-R1-03` public `/health` and `MC-R5-05` deployed task page exist; no create/update workflow capture or test record. |
| T2 — Container cooperation | `CAPTURED_PENDING_REVIEW` | `MC-R6-02` (compose health/status), `MC-R6-05` (network), `MC-R6-06` (logs) exist; no test record. |
| T3 — Persistence | `CAPTURED_PENDING_REVIEW` | `MC-R6-07` database recreation persistence exists; EC2 stop/start persistence not captured (`MC-R4`); no test record. |
| T4 — Storage protection | `CAPTURED_PENDING_REVIEW` | `MC-R5-07` 2-version history, `MC-R5-05` upload, `MC-R5-06` download exist; restricted/direct-access denial evidence missing; no test record. |
| T5 — Recovery | `CAPTURED_PENDING_REVIEW` | `MC-R4-*` snapshot/restore and `MC-R6-08/09/10` failure/recovery exist; no consolidated test record. |
| T6 — Security | `CAPTURED_PENDING_REVIEW` | Subnet/route/SG configuration captures exist; blocked-path network tests and IAM allowed/denied evidence are missing; no test record. |
| T7 — Automation | `CAPTURED_PENDING_REVIEW` | Script and `MC-R7-01..04` captures exist; no test record. |
| T8 — Operational failure | `CAPTURED_PENDING_REVIEW` | `MC-R6-08/09/10` plus untracked R8 operational captures exist; no diagnosis/recovery test record with pass/fail outcome. |

## Research decisions pending

- `submission/milestone-c/research/decision-01-compute-choice.md` — pending.
- `submission/milestone-c/research/decision-02-storage-choice.md` — pending.
- `submission/milestone-c/research/decision-03-deployment-topology.md` — pending.
- `submission/milestone-c/research/measurement-summary.md` — pending. `MC-R6-01` provides a captured build measurement (303.49 s first timed build vs 1.99 s unchanged rebuild, with cold-cache limitation stated); it still needs review and integration.

Each decision must compare at least two feasible alternatives, cite at least one reliable source, label evidence as measured/estimated/opinion, state a justified choice, and note limitations.

## Remaining blockers and ordered final-documentation roadmap

Still missing or incomplete:

- Final technical report (~5–10 pages) and PDF (`submission/milestone-c/report/` and `final/` contain only `.gitkeep`).
- Milestone C as-built AWS architecture diagram showing actual users, EC2, VPC/subnets, security groups, IAM, EBS, S3, and data flows (only the Milestone B diagram and archived proposal diagram exist).
- T1–T8 test-record document with expected/actual/pass-fail/date/evidence references; R2 allowed/blocked path tests; R3 STS/allowed/denied/permission-matrix evidence; R5 restricted-access denial and presigned-URL record; R4 EC2 stop/start persistence; R1 public workflow capture and bootstrap/AMI rationale.
- R6 clean-deployment evidence from the documented repository; nine untracked R6 PNGs (commit/package decision); image-size comparison optional (build-time measurement already captured).
- R8 cost estimate table (region, assumptions, hidden charges) and tested cleanup checklist; no failure diagnosis/recovery record or consolidated operations record. Nine untracked R8 captures exist for EC2 status, CloudWatch CPU metrics, Docker runtime metrics, Compose health, EBS cost/snapshot inventory, and S3 versioning/Block Public Access/storage inventory, pending review.
- Three research decision documents and measurement summary.
- Source references, individual contribution table, and AI-assistance declaration.
- README update for AWS deployment, troubleshooting, teardown, and S3 attachment feature/config/routes; final package/ZIP and link check.

Ordered roadmap:

1. Review captured evidence and reconcile all tracking files; commit or package the nine untracked R6 PNGs and nine untracked R8 PNGs.
2. Create the T1–T8 test-record file from existing captures, marking unsupported items honestly.
3. Create R8 cost estimate and tested cleanup checklist (R8 captures exist but are untracked and pending review).
4. Create the three research decision documents and measurement summary using `MC-R6-01` (labeled measured with limitations).
5. Create the Milestone C as-built architecture diagram from verified evidence.
6. Update `README.md` (AWS deployment, troubleshooting, teardown, S3 attachments, Milestone C links).
7. Write the final technical report assembling sections 1–6 and appendices, citing exact evidence filenames.
8. Add contribution log and AI declaration, then package and verify the final submission.

Additional capture tasks (only if the team chooses to close the remaining evidence gaps): R1-04 public workflow, R2 allowed/blocked tests, R3 STS/allowed/denied/matrix plus replacement captures, R4 stop/start persistence, R5 restricted-access denial/presigned proof, R6 clean deployment, R8 failure diagnosis/recovery record, cost estimate, and cleanup checklist.

## Deliverables still pending

- Final report and PDF: `submission/milestone-c/report/` and `submission/milestone-c/final/` are empty.
- As-built architecture diagram: pending.
- T1–T8 test records: pending.
- Cost analysis and cleanup checklist: pending (R8 inventory captures exist; no cost estimate or cleanup checklist file exists).
- References, contribution log, AI-assistance declaration: pending.
- Final package/archive: pending.

## History

- C0.1–C0.2: created `submission/milestone-c/` workspace and initial requirement tracking.
- C1.1: local read-only AWS inventory blocked by `NoCredentials`; records saved in `evidence/00-baseline/C1.1-aws-readonly-inventory.md`.
- C2.1–C2.2: S3 integration reconnaissance and attachment design documented in `evidence/05-r5-s3/C2.2-s3-attachment-design.md`.
- Later repository work: implemented S3 attachments with tests; captured R1–R8 evidence screenshots; added `scripts/aws/inspect-resources.sh` (R7); added `MC-R6-01-docker-build-measurement.txt` (R6).
- 2026-12-16 tracking reconciliation: current state includes nine untracked R6 PNGs and nine untracked R8 PNGs (the R8 captures appeared during this reconciliation and are recorded as untracked local files pending review).
- 2026-12-16 tracking update: updated `PROJECT_STATUS.md`, `submission/milestone-c/evidence-index.md`, and `AGENTS.md` with actual files, Git tracking status, and honest remaining gaps. No application, config, evidence, or other documentation files were changed.
