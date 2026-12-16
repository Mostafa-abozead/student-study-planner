# Student Study Planner — Project Status

**Status date:** 2026-12-16
**Current phase:** Milestone C
**Current task:** C2.2 — document S3 attachment design decisions (documentation complete; awaiting review)
**Next task:** Confirm unresolved S3 prerequisites and proceed with the approved follow-up task; rerun blocked C1.1 AWS inspection when authorized credentials are available

## Milestone status

| Milestone | Status | Notes |
|---|---|---|
| Milestone A | Archived | Historical records are preserved under `docs/archive/milestone-a/` and are not current-state evidence. |
| Milestone B | **CLOSED — accepted by owner** | The accepted package is preserved under `submission/milestone-b/` and must remain unchanged. |
| Milestone C | **IN PROGRESS** | Tracking workspace created under `submission/milestone-c/`. All Milestone C evidence and deliverables remain pending. |

Milestone B is closed and immutable. Do not rebuild, replace, or refactor working application or AWS components. New Milestone C evidence belongs under `submission/milestone-c/`.

## Objective and actual architecture

The application is a server-rendered Flask/Jinja2 coursework task planner backed by SQLAlchemy and PostgreSQL. Supported task workflows are create, list, filter (course/status/priority), retrieve, edit, status-update, and confirm-then-POST-delete. Task fields are title, course, description, due date, priority, and status. Study-document uploads and S3 integration are not implemented; the application has no authentication.

Local Docker architecture:

- `web`: built from the project `Dockerfile` (`python:3.12-slim`, dependency installation before application copy, non-root `app` user, Gunicorn with 2 workers, internal port 8000). Local Compose publishes it to `127.0.0.1:${WEB_PORT:-5000}` and defines an HTTP `/health` health check.
- `db`: `postgres:16-alpine` with a `pg_isready` health check, `restart: unless-stopped`, and PostgreSQL data in the named `postgres_data` volume. Port 5432 is not published to the host; `web` reaches it as `db:5432` over the internal Compose network and waits for `db` to become healthy.
- `compose.ec2.yaml`: EC2-only override that replaces the named database volume with a bind mount from `${EBS_DATA_DIR}` (the separately mounted EBS data location) and publishes `web` on host port 80. Its presence is configuration only and does not prove a deployed EC2 state.

## R1–R8 status

Status values follow `submission/milestone-c/evidence-index.md`: `PENDING_REVALIDATION`, `PENDING_IMPLEMENTATION`, `PENDING_CAPTURE`, `VERIFIED_AND_RECORDED`. No Milestone C item is currently `VERIFIED_AND_RECORDED`.

| Requirement | Previous work (not current Milestone C proof) | Current status | Missing / next evidence |
|---|---|---|---|
| R1 — EC2 | Reported previously deployed and tested. | `PENDING_REVALIDATION` | C1.1 live inspection BLOCKED (`NoCredentials`). Live instance details/status checks, public `/health`, and public task workflow; MC-R1-01 through MC-R1-04 (MC-R1-01 stale from Milestone B; others blocked/missing). Also document EC2 bootstrap/server installation steps and AMI/instance-type selection rationale in the report/test record. |
| R2 — VPC/network | Resources were created and network tests were reported successful previously. | `PENDING_REVALIDATION` | C1.1 live inspection BLOCKED (`NoCredentials`). Organize/check raw allowed-http, blocked-database, and blocked-SSH test evidence (missing) and capture live VPC/subnet/route/security-group evidence; MC-R2-01 through MC-R2-04 stale from Milestone B; MC-R2-05 through MC-R2-07 missing. |
| R3 — IAM | `LabInstanceProfile`/`LabRole` were inspected; an IAM policy read was denied. | `PENDING_REVALIDATION` | C1.1 live inspection BLOCKED (`NoCredentials`). Capture current instance-profile (stale historical only), STS identity, allowed/denied action, and permission-matrix (missing) evidence; MC-R3-01 through MC-R3-05. Restricted policies were not requested. |
| R4 — EBS | Data volume, persistence, EC2 stop/start, snapshot, and restore database test were successfully performed in previous sessions. | `PENDING_REVALIDATION` | C1.1 live inspection BLOCKED (`NoCredentials`). Do not recreate resources. Revalidate existing volume/mount/snapshot state and organize available persistence, stop/start, and restore evidence; MC-R4-01 through MC-R4-06 all blocked; storage-layer explanation missing in report/test record. |
| R5 — S3 | Not implemented; application S3 integration is missing. C2.1 reconnaissance accepted; C2.2 documented the approved MVP private S3 attachment design in `submission/milestone-c/evidence/05-r5-s3/C2.2-s3-attachment-design.md`. | `PENDING_IMPLEMENTATION` | Resolve prerequisites (bucket name/region; bucket existence/versioning/Block Public Access; `LabInstanceProfile` `s3:PutObject`/`s3:GetObject`; boto3 credential access inside EC2 `web` container; upload file-type policy). Implement the planned bucket/versioning/object-access and task-attachment workflow, then capture MC-R5-01 through MC-R5-08. |
| R6 — Docker | `Dockerfile` and Compose already contain useful improvements (slim base, dependency ordering, non-root user, health checks, restart policy, unpublished database port, EC2 override). | `PENDING_REVALIDATION` | Evaluate existing improvements; explicitly track two improvements (non-root execution; dependency-layer caching) and at least one measured comparison; capture build measurement, image-size comparison, Compose health/logs, troubleshooting plus restart/recreation, and clean deployment from the documented repository; MC-R6-01 through MC-R6-05 and report tracking. Do not assume new Docker changes are necessary. |
| R7 — AWS CLI | No project-specific reusable operations script exists. | `PENDING_IMPLEMENTATION` | Create the reusable script with comments/inputs/expected results/safe error handling and capture help plus at least three meaningful operations across at least two AWS services (planned: EC2, EBS, S3); MC-R7-01 through MC-R7-04. Explain one advantage and one limitation of AWS CLI versus AWS Management Console in the report. |
| R8 — Operations | No consolidated Milestone C operations package exists. | `PENDING_CAPTURE` for evidence/cost; `PENDING_IMPLEMENTATION` for tested cleanup checklist | Explicitly capture EC2 status/metrics or CloudWatch metrics (where accessible), Docker health/status and relevant service logs, failure diagnosis/recovery evidence, cost estimate, and tested cleanup checklist; MC-R8-01 through MC-R8-06 and MC-R6-03. |

Previously reported work is not fresh verification. Archived AWS descriptions, audits, runbooks, and screenshots are historical or point-in-time records, not current-state proof. Do not copy archived AWS state into Milestone C documentation.

## C1.1 read-only AWS inventory result

**Result: BLOCKED — AWS credentials unavailable. No AWS resource state was observed or changed.**

- Successful local check: `aws --version` returned `aws-cli/2.43.7`.
- Failed read-only check: `aws sts get-caller-identity --region us-east-1 --output json` returned `NoCredentials: Unable to locate credentials` (exit code 253). This is missing credentials, not an IAM permission denial.
- Not inspected due to the blocker: active identity/region, EC2 instance details/status checks, VPC/subnets/route tables/Internet Gateway/security groups, IAM instance-profile association (restricted policies not read), EBS volumes/attachments/snapshots/restore-test resources, and current EC2 public endpoint `/health`. Old public IPs were not assumed valid.
- Sanitized blocker record, existing-evidence review, R1–R4 classifications, and safe read-only manual commands are saved in `submission/milestone-c/evidence/00-baseline/C1.1-aws-readonly-inventory.md`.
- R1–R4 classification summary: no `VERIFIED` items; old Milestone B point-in-time screenshots/archive references are `STALE`; missing test/document artifacts are `MISSING`; live AWS-dependent items are `BLOCKED`. No `.env`, `.aws`, environment-variable values, credentials, tokens, or private keys were read or printed.

## C2.1–C2.2 S3 attachment design

- **C2.1 — S3 integration reconnaissance:** accepted. Read-only inspection of the current local working tree found no existing S3/attachment code, metadata, boto3 dependency, or configuration; existing Flask task model/routes/templates, `db.create_all()` startup, pytest fixtures, Compose files, `.env.example`, and `.gitignore` were reviewed. No files were changed in C2.1.
- **C2.2 — S3 attachment design decisions:** documented in `submission/milestone-c/evidence/05-r5-s3/C2.2-s3-attachment-design.md`. Recorded decisions: separate one-to-one `TaskAttachment` table; metadata only in PostgreSQL (never bytes); stable key `tasks/<task_id>/attachment` for S3 versioning demonstration; short-lived presigned GET URLs with 300-second default expiry; provisional configurable 5 MB upload limit; boto3 default credential chain/EC2 instance role with no permanent access keys; Block Public Access enabled and no public ACLs; deleting a task removes attachment metadata but not S3 objects/versions; S3 configuration optional at startup so existing task workflows continue; no application authentication documented as an MVP security limitation (anyone able to access a task page may request its download URL).
- **Unresolved prerequisites:** bucket name and region; live verification of bucket existence, versioning, and Block Public Access; live verification of `LabInstanceProfile` `s3:PutObject`/`s3:GetObject`; test of boto3 credential access from inside the EC2 `web` container; final upload file-type policy before implementation.
- No application, dependency, Docker/Compose, AWS resource, or AWS API changes were made in C2.1/C2.2. No R5 evidence has been captured; R5 remains `PENDING_IMPLEMENTATION`.

## Test-case status (T1–T8)

| Test | Status | Missing evidence / note |
|---|---|---|
| T1 — Reachability | `PENDING_REVALIDATION` | No current Milestone C proof that a user reaches the deployed EC2 application and completes a meaningful workflow; MC-R1-03/MC-R1-04 pending. |
| T2 — Container cooperation | `PENDING_CAPTURE` | Two-service Compose configuration exists, but evidence is not yet captured. Explicitly require evidence that `web` and `db` communicate successfully (DB-backed request/query over the internal Compose network to `db:5432`), in addition to service health/status and representative logs; MC-R6-03, MC-R6-05, and the T2 test record/report pending. |
| T3 — Persistence | `PENDING_REVALIDATION` | Container-recreation persistence was reported previously; current evidence is not organized/revalidated; MC-R4-03/MC-R4-04 pending. |
| T4 — Storage protection | `PENDING_IMPLEMENTATION` | S3 version history and controlled object access are not implemented; MC-R5-01 through MC-R5-08 pending. |
| T5 — Recovery | `PENDING_REVALIDATION` | EBS snapshot/restore was reported performed previously; available evidence must be organized/revalidated and operational failure recovery is still pending; MC-R4-05/MC-R4-06/MC-R8-04 pending. |
| T6 — Security | `PENDING_REVALIDATION` | Previous VPC tests and IAM inspection/denial are not current proof; fresh allowed/blocked network and IAM allowed/denied evidence pending; MC-R2-05 through MC-R2-07 and MC-R3-01 through MC-R3-05 pending. |
| T7 — Automation | `PENDING_IMPLEMENTATION` | Reusable AWS CLI operations script is missing; MC-R7-01 through MC-R7-04 pending. |
| T8 — Operational failure | `PENDING_CAPTURE` | Failure scenario, diagnosis, recovery, and verified outcome not yet completed; MC-R8-03/MC-R8-04 pending. |

Every T1–T8 record will need goal, input/steps, expected output, actual result, pass/fail outcome, date, and evidence reference once captured.

## Research decisions pending

- `submission/milestone-c/research/decision-01-compute-choice.md` — pending.
- `submission/milestone-c/research/decision-02-storage-choice.md` — pending.
- `submission/milestone-c/research/decision-03-deployment-topology.md` — pending.
- `submission/milestone-c/research/measurement-summary.md` — pending; at least one decision requires a small supporting measurement/experiment.

Each decision must compare at least two feasible alternatives, cite at least one reliable source, label evidence as measured/estimated/opinion, state a justified choice, and note limitations.

## AWS resources requiring live revalidation

No live AWS inventory or API check succeeded in C0.1 or C0.2. C1.1 attempted only `aws sts get-caller-identity --region us-east-1` and was blocked by `NoCredentials`. The following require read-only live verification before any current-state claim, without assuming archived audit or runbook content:

- AWS identity, permitted Region, and account/lab context.
- EC2 instance(s): existence, state, AMI, instance type, Availability Zone, public/private IP, status checks, and public application endpoint.
- Custom VPC, public/private subnets, route tables, Internet Gateway attachment/routes, and security group inbound rules.
- IAM instance profile/role association (`LabInstanceProfile`/`LabRole`) and allowed/denied action behavior, including the previously observed policy-read restriction.
- EBS data volume(s): attachment, Availability Zone, mount state, snapshot(s), and restored-volume/database evidence.
- S3 resources are not claimed to exist; R5 remains unimplemented.

## Final deliverables pending

- Final technical report and PDF: pending (`report/`, `final/`).
- High-quality architecture diagram of actual deployed resources and data flows: pending.
- Organized final README covering prerequisites, local startup, AWS deployment, testing, troubleshooting, and teardown: pending (README was not modified in C0.1).
- Final package/archive: pending.
- Test-case evidence record, cost analysis, references, individual contribution table, and AI-assistance declaration: pending.

## C0.1–C0.2 workspace

C0.1 created `submission/milestone-c/` with `evidence-index.md`, evidence subdirectories `00-baseline` through `09-research`, and `research/`, `report/`, and `final/` using `.gitkeep` placeholders. C0.2 updated only `submission/milestone-c/evidence-index.md` and `PROJECT_STATUS.md` to add requirement coverage tracking (R1 bootstrap/selection rationale; R4 storage-layer explanation; R6 two improvements, measured comparison, clean deployment, build/logs/troubleshooting/restart-recreation; R7 CLI versus Console explanation and three-operation/two-service requirement; R8 EC2/CloudWatch metrics, Docker health/status, and service logs; T2 successful `web`–`db` communication). No evidence was marked verified. No fake evidence, PDF, or ZIP was created. No Docker or AWS operations were executed, and no commit or push was performed.

## C1.1 workspace update

C1.1 saved the sanitized read-only inspection attempt and blocker record at `submission/milestone-c/evidence/00-baseline/C1.1-aws-readonly-inventory.md`, classified all R1–R4 evidence items as `VERIFIED`/`MISSING`/`STALE`/`BLOCKED` in `submission/milestone-c/evidence-index.md`, and updated this status file. Only local file inspection and the read-only `aws sts get-caller-identity --region us-east-1` check were performed; no AWS resources were changed and no commit or push was performed.

## C2.1–C2.2 workspace update

C2.1 reconnaissance was accepted without file changes. C2.2 added `submission/milestone-c/evidence/05-r5-s3/C2.2-s3-attachment-design.md` documenting the approved MVP S3 attachment design and unresolved prerequisites, and updated `submission/milestone-c/evidence-index.md` and this status file. No application, test, dependency, Docker/Compose, or deployment files were changed; no AWS resources or API calls were made; no commit or push was performed.
