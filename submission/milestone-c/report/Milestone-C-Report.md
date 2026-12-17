# Student Study Planner — Milestone C Final Technical Report

**Course:** CSE363 Cloud Computing Project

**Deliverable:** Milestone C — final technical report and documentation package

**Date compiled:** 2026-12-17 (evidence captures dated 2026-12-16 where recorded; final consolidation/closure pass 2026-12-17)

**Team:** Mostafa Abozead; Omar Abdou; Farah Ghassan Ahmed; Habiba Hamada Zakaria; Abdelrahman Hamed; Mohamed Sedeek *(six names/spellings and planned lead areas from the archived Milestone A proposal; see Appendix B for repository-verifiable facts and the owner-confirmation fields still required)*

**Evidence status:** Closure Stages 1–7 and the final consolidation/closure pass (2026-12-17) used existing repository artifacts, static implementation/build-input inspection, captured screenshots/logs (including the recorded `MC-R6-01` build measurement), and supplied QA/owner records. Appendices B and C were completed from Milestone A and known AI-assistance records; research records were consolidated in `submission/milestone-c/research/` and the empty `evidence/09-research/` placeholder was removed; `.dockerignore` now excludes `submission/` from the Docker build context. The project owner explicitly confirmed on 2026-12-17 that all AWS-related tests and operations required for the project have already been performed successfully and does not want them repeated. Those items are recorded with the verification basis **"Owner-confirmed successful execution; not independently re-executed during documentation closure."** No live AWS action and no Docker/AWS test or benchmark was performed, and no AWS state was independently re-validated during documentation closure; evidence-attachment and measurement limitations are marked explicitly throughout.

**Submission readiness:** **READY WITH OWNER INPUTS — NOT YET SUBMISSION-READY.** Repository-verifiable report content, Appendices B/C (with Milestone A roster and known AI-assistance details), and PDF synchronization are complete. Before submission, the owner must confirm the active roster and each member's actual contribution/task, date, matching commit/evidence, and live-demonstration participation in Appendix B; confirm the Appendix C review/responsibility acknowledgement (and any required per-member attribution or recorded OpenCode model/version); confirm cleanup execution only if the course requires a tested-cleanup record; and approve Git staging/commit/push. Do not treat this package as submission-ready until those owner inputs are confirmed.

---

## 1. Introduction

### 1.1 Problem and users

University students often track coursework deadlines across notes, calendars, and messaging apps, making upcoming work and study materials hard to find in one place. **Student Study Planner** is a lightweight server-rendered web application for students to record coursework tasks (title, course, description, due date, priority, status), track progress, and optionally attach small study documents. The project uses synthetic test data only and does not require or store sensitive personal information.

### 1.2 Scope and functional requirements

The implemented MVP supports these workflows:

- Create a task through a server-validated form (`POST /tasks`).
- List tasks and filter by course, status, and priority (`GET /tasks`).
- Retrieve and view a task detail page (`GET /tasks/<id>`).
- Edit task fields or update only status (`GET/POST /tasks/<id>/edit`, `POST /tasks/<id>/status`).
- Confirm and delete a task with a POST request (`GET/POST /tasks/<id>/delete`).
- Optionally upload/replace one attachment per task and download it via a short-lived presigned URL redirect (`POST /tasks/<id>/attachments`, `GET /tasks/<id>/attachment`).
- Check application/database/table health at `GET /health`, returning HTTP 503 if the database is unavailable or the `tasks` table is missing.

Validation is server-side: required fields, field lengths, ISO due date, and allowed priority/status values are checked. Attachment upload validates sanitized filename extension and client-declared MIME type against a fixed allowlist, enforces a configurable size limit (default 5 MB), stores bytes in S3 at a stable key, and stores metadata in PostgreSQL. The application has **no authentication**; anyone who can reach a task page can access its task and attachment actions. That is a documented MVP security boundary, not a user-isolation feature.

### 1.3 Implementation and documentation package

The application is implemented in Flask/Jinja2 with SQLAlchemy and PostgreSQL, containerized with a student-authored `Dockerfile` and `compose.yaml`, with an EC2-specific `compose.ec2.yaml` override and a reusable read-only AWS CLI script. This report covers the as-built architecture, implementation evidence, three engineering decisions with alternatives, verification status (R1–R8 and T1–T8), recovery and limitations, cost awareness, and cleanup planning. Full evidence links are in the [Milestone C evidence index](../evidence-index.md) and full per-test records are in [T1–T8 test records](T1-T8-test-records.md).

---

## 2. Architecture and data flows

### 2.1 As-built AWS architecture

![Milestone C as-built architecture](../final/Milestone-C-Architecture.png)

*Figure 1. As-built architecture from captured evidence ([editable DOT source](../final/Milestone-C-Architecture.dot)). Solid elements are evidenced as deployed; dashed elements are conceptual/not-deployed, restored-state, or inferred relationships. The private subnet is configuration only and hosts no workload.*

The architecture is a **single Linux EC2 instance in a custom VPC public subnet** running both Docker Compose services, with separate EBS storage for PostgreSQL data and a private S3 bucket for attachments. Captured resources:

| Resource | Captured state and identifiers | Evidence |
|---|---|---|
| EC2 instance | `i-07cebb64a1b4a26b3`, `t3.small`, `us-east-1a`, running, 3/3 status checks, private `10.20.1.170`, public IPv4 dynamic | `MC-R1-01`, `MC-R1-02`, `MC-R8-01` |
| VPC / subnets | `vpc-013a17ff76dea6c59` `10.20.0.0/16`; public `10.20.1.0/24`; private `10.20.2.0/24`; both `us-east-1a` | `MC-R2-01`, `MC-R2-02` |
| Routing / gateway | Public route `0.0.0.0/0` → `igw-003ea406b77452827`; private local-only route; no NAT Gateway | `MC-R2-03` |
| Security Group | `sg-0c87bae3546ee0684`: TCP 80 from `0.0.0.0/0`; TCP 22 from a prefix list and `154.181.132.135/32`; **no TCP 5432 ingress rule** | `MC-R2-04` |
| IAM | `LabRole` via `LabInstanceProfile`, 7 attached policies (3 customer-managed VocLab policies), no static keys in app | `MC-R3-01`, code inspection |
| EBS data volume | `vol-026424a47d8678b69`, 20 GiB gp3, attached `/dev/sdf` (NVMe `/dev/nvme1n1`), mounted `/mnt/study-data` (XFS) | `MC-R4-01`, `MC-R6-04`, `MC-R8-05` |
| EBS restore-test volume | `vol-09af7c0a174d357f0`, 20 GiB gp3, restored from snapshot, attached | `MC-R4-03`, `MC-R8-05` |
| EBS snapshot | `snap-055ff8d0859a2e24e`, 20 GiB, completed 100%, source `vol-026424a47d8678b69` | `MC-R4-02`, `MC-R8-06` |
| S3 bucket | Private bucket in `us-east-1` (bucket name not reproduced here), versioning Enabled, Block Public Access all four settings On, no bucket policy captured; key `tasks/1/attachment` has two versions (124 B/90 B) | `MC-R5-01`–`MC-R5-03`, `MC-R5-07`, `MC-R8-07`–`MC-R8-09` |

**Deployed versus conceptual:** the EC2 instance, its Docker Compose stack, the EBS data volume, the snapshot/restored volume, and the S3 bucket are evidenced as deployed. The private subnet exists with a local-only route table and **no workload** — it is a conceptual internal-tier placement, not an active second tier. No NAT Gateway, load balancer, HTTPS reverse proxy, Route 53 zone, RDS database, S3 static website, or private-subnet EC2 instance is deployed or evidenced.

### 2.2 Data flows

1. **HTTP user flow:** student browser → EC2 public IPv4 on TCP port 80 → public route table → Internet Gateway → Security Group → EC2 host port 80 → Docker published port `80→8000` → Gunicorn `web` container (port 8000).
2. **Database flow:** `web` connects to PostgreSQL as `db:5432` over the Compose network `student-study-planner_default`; PostgreSQL port 5432 is never published to the EC2 host and the Security Group has no 5432 ingress rule. PostgreSQL files are bind-mounted from `/mnt/study-data/postgres` on the attached EBS volume.
3. **Attachment upload flow:** authenticated-by-instance-role `web` calls S3 `PutObject` with `tasks/<task_id>/attachment`; metadata is stored in PostgreSQL `TaskAttachment`. The application does not set public ACLs or delete S3 objects.
4. **Attachment download flow:** `web` looks up metadata and redirects the browser to a short-lived presigned GET URL (default 300 s, maximum 604800 s) over HTTPS; the bucket remains private.
5. **Recovery flow:** EBS snapshot of the data volume restores to a new volume; the captured restore-test database read row `EBS-PERSISTENCE-TEST`.
6. **Operations flow:** EC2 status checks, CloudWatch `CPUUtilization` datapoints, `docker stats`, Compose health, container logs, and read-only CLI inventory were captured. No CloudWatch alarms are evidenced.

The public IPv4 address is dynamic across stop/start: captures show `3.238.89.157` and `3.218.143.114` for the same instance. Neither address should be treated as permanent.

---

## 3. Implementation

### 3.1 EC2 compute and application delivery (R1)

The captured instance is `i-07cebb64a1b4a26b3`, `t3.small`, `us-east-1a` in `us-east-1`, running with system and instance checks `ok` (`MC-R1-01`, `MC-R1-02`, `MC-R8-01`). Public `/health` returned `{"status":"ok","database":"connected"}` (`MC-R1-03`, and public attachment pages in `MC-R5-05`/`MC-R5-06`). The `t3.small` size is a cost-conscious small-instance choice for two light containers; the instance role profile is `LabInstanceProfile`/`LabRole` (`MC-R3-01`). The instance **AMI ID is captured in `MC-R1-04-ec2-ami-details.png`**; only a live bootstrap transcript was not recorded, so the following bootstrap procedure is reconstructed from the repository's documented configuration and must not be represented as an observed command log:

1. Launch a Linux EC2 instance in the public subnet with the pre-provisioned lab instance profile; attach the separately created EBS data volume in the same Availability Zone.
2. Install Docker Engine and the Docker Compose plugin; install Git and AWS CLI v2 if not present.
3. Clone this repository; create and mount the filesystem for the data volume at `/mnt/study-data`.
4. Create `/mnt/study-data/postgres` and set the environment file (`.env` from `.env.example`) with database settings and `EBS_DATA_DIR=/mnt/study-data/postgres`; configure non-secret S3 settings (`S3_BUCKET_NAME`, `AWS_REGION`); never commit `.env` or credentials.
5. Run `docker compose -f compose.yaml -f compose.ec2.yaml up -d --build`; confirm `docker compose ... ps` shows `db` healthy and `web` healthy and `curl http://127.0.0.1/health` returns 200.

The Security Group permits HTTP 80 from anywhere for the public demo and SSH 22 only from a prefix list and one `/32` source; it has no database port rule. The prefix-list identity and project-rule rationale are not expanded in the capture. The required public task create/update/retrieve/filtered-list workflow on the deployed endpoint is **owner-confirmed as successfully executed** (2026-12-17; not independently re-executed); no execution transcript is attached (`MC-R1-05` remains a prepared procedure file), which is an evidence-attachment limitation rather than a not-tested execution gap.

### 3.2 VPC, subnets, and network isolation (R2)

`MC-R2-01`–`MC-R2-04` establish custom VPC `10.20.0.0/16`, public subnet `10.20.1.0/24` (`us-east-1a`, public route table, default `0.0.0.0/0` route to `igw-003ea406b77452827`), private subnet `10.20.2.0/24` (`us-east-1a`, local `10.20.0.0/16` route only), and Security Group `sg-0c87bae3546ee0684` with HTTP 80, two restricted SSH sources, and no 5432 ingress. The private subnet has no Internet route and no NAT Gateway; it hosts no workload because an instance without an internet path cannot pull images/packages directly. Database isolation relies on two layers: no published Compose port and no Security Group 5432 ingress rule. Allowed paths are shown by public `/health` (`MC-R1-03`) and internal Compose/database health (`MC-R6-02`). The required external TCP/5432 blocked attempt and unauthorized-source SSH blocked attempt were **owner-confirmed as successfully executed** (2026-12-17; not independently re-executed); `MC-R2-05`/`MC-R2-06` remain prepared procedure files with no attached external probe outputs, which is recorded as an evidence-attachment limitation for R2/T6.

### 3.3 IAM and access control (R3)

`MC-R3-01` shows `LabRole` attached through `LabInstanceProfile` with seven policies, including three customer-managed Vocational Lab policies; policy actions are truncated and not readable in the capture. `MC-R3-02` is byte-identical to `MC-R3-01`; `MC-R3-03` shows the global IAM policy list, not role details. `MC-R3-04` captures an STS caller identity showing an assumed `LabRole` session associated with the instance at capture time. `MC-R3-05` captures `simulate-principal-policy` returning `ImplicitDeny` for the restricted `iam:CreateUser` action. It is a simulator result, not an actual denied API request; the specification's fallback for operations restricted by the lab makes this a reasonable equivalent. The owner confirmed on 2026-12-17 that the required AWS-related IAM tests/operations were successfully performed (not independently re-executed). No IAM mutation was attempted and no written instructor acceptance/WAIVER is on file, so the item is **not WAIVED**. Exact policy JSON/trust-policy details are not attached, so least-privilege scope is not independently established. The application uses boto3's default credential provider chain (no static keys or public ACLs). Observed allowed behavior includes S3 object/version access via role-authorized application flows and CLI inventory (`MC-R5-05`–`MC-R5-07`, `MC-R7-02`–`MC-R7-04`). The [IAM permission matrix](../evidence/03-r3-iam/MC-R3-06-permission-matrix.md) distinguishes these observations and limits.

### 3.4 EBS persistent storage and recovery (R4)

The data volume `vol-026424a47d8678b69` is a separate 20 GiB gp3 volume attached to the instance (device `/dev/sdf`, visible as `/dev/nvme1n1`), mounted at `/mnt/study-data` (XFS), and bind-mounted to `/var/lib/postgresql/data` via `compose.ec2.yaml` (`MC-R4-01`, `MC-R6-04`). The base Compose file uses a Docker named volume (`postgres_data`) locally; the EC2 override replaces that mount with the EBS host directory. **Storage layers:** the container writable layer is ephemeral; Docker named volumes persist on the host under Docker management; an EBS-backed bind mount persists outside the container lifecycle on a separate block device that can be snapshotted/restored independently.

Snapshot `snap-055ff8d0859a2e24e` (20 GiB) completed 100%, restored volume `vol-09af7c0a174d357f0` attached, the mount showed a 20 GiB filesystem, and the restore-test database contained `EBS-PERSISTENCE-TEST` (`MC-R4-02`–`MC-R4-05`). Container recreation persistence passed (`MC-R6-07`). The required EBS snapshot/restore recovery and EC2 stop/start persistence were **owner-confirmed as successfully executed** on 2026-12-17 (not independently re-executed). Evidence-attachment limitations: the attached restore mount screenshot shows two 20 GiB devices without an explicit volume-ID-to-device mapping (`MC-R4-06` records the gap and read-only mapping procedure), and `MC-R4-07` remains a prepared procedure file with no attached stop/start transcript. R4 and T3/T5 are therefore PASS on owner-confirmed execution with these documented attachment limitations.

### 3.5 S3 object storage, versioning, and protected sharing (R5)

The bucket was created in `us-east-1`, versioning is `Enabled`, and Block Public Access is `On` with all four settings enabled and no bucket policy (`MC-R5-01`–`MC-R5-03`). Fixtures `s3-test-v1.txt` (90 bytes) and `s3-test-v2.txt` (124 bytes) were uploaded in sequence through the task detail page, with download observed (`MC-R5-05`, `MC-R5-06`). `MC-R5-07` shows two versions for `tasks/1/attachment` (124-byte latest, 90-byte previous) and `PASS: Previous S3 version is preserved`. The application stores only metadata in PostgreSQL (`TaskAttachment`), uses a stable key per task, validates allowed extensions/declared MIME types, enforces configurable size limits, redirects downloads to presigned GET URLs (default 300 s; maximum 604800 s), and never calls S3 deletion APIs. S3 configuration is optional at startup so normal task pages work without it. No unauthenticated direct-object denial or explicit presigned-URL string capture exists; those are optional strengthening items, not required T4 gaps. S3 is used for files because objects are content blobs benefiting from versioning/presigned access without bloating relational backups; EBS is used for PostgreSQL files needing block-level database I/O and snapshot recovery.

### 3.6 Docker and multi-container deployment (R6)

`Dockerfile` uses `python:3.12-slim`, copies `requirements.txt` before application source for dependency-layer caching, creates/switches to non-root `app` (`uid=999`), exposes 8000, and runs Gunicorn with 2 workers. `.dockerignore` excludes VCS, caches, secrets, docs, tests, `submission/`, and local data. `compose.yaml` defines `web` (Flask/Gunicorn, host port 80→8000 in EC2 override, health check, `restart: unless-stopped`) and `db` (`postgres:16-alpine`, `pg_isready` health check, named volume locally, unpublished 5432, restart policy). `.env.example` has safe placeholders and no secrets. Existing deployment captures cover healthy services (`MC-R6-02`), non-root user (`MC-R6-03`), EBS bind mount (`MC-R6-04`), Compose network (`MC-R6-05`), logs (`MC-R6-06`), DB recreation persistence (`MC-R6-07`), and manual web stop/restart (`MC-R6-08`–`MC-R6-10`, overlapping captures). A separate isolated local test is recorded in `MC-R6-11`: temporary context built from selected current repository files, Compose build/start, both health checks, HTTP health, representative task create/update/detail/list, DB-container recreation persistence, logs, and named-volume configuration all passed. Only its uniquely named containers were stopped; its volume was retained. The owner confirmed on 2026-12-17 that required deployed EC2/Docker operations/tests were successfully performed (not independently re-executed). R6 is assessed as **PASS on this evidence-based basis** (implementation inspection + captured deployment evidence + isolated local clean Compose deployment + build measurement + owner-confirmed deployed operations), not solely from the AWS confirmation. Evidence-attachment limitation: no fresh-clone/EC2 redeploy transcript is attached (the local isolated test used a temporary context of selected repository files and `MC-R6-11` explicitly does not claim a fresh clone or EC2 test); existing `MC-R6-08`–`MC-R6-10` overlap.

**Docker improvements and measured comparison (`MC-R6-01`):** the two implemented image/runtime improvements are **dependency-layer caching** (`requirements.txt` copied and installed before application source) and **non-root execution** (`USER app`; `uid=999(app)` in `MC-R6-03`). First timed `docker compose build web` took **303.49 s**, with the dependency `pip install` layer fresh at **295.0 s**; repeating the unchanged build immediately afterward took **1.99 s**, with all six layer/content Dockerfile steps reported `CACHED` (base metadata lookup 1.2 s). Derived from these measured values: **301.50 s** less elapsed time (about **152.5×** lower / **99.34%** reduction) in this session. Image ID `sha256:6bf14be1...`, size 320,361,607 bytes (305.52 MiB), `linux/amd64`. This is an **initial timed build versus an unchanged cached rebuild, not a cold-cache benchmark**: the first build was already partially cached (`WORKDIR /app` CACHED), an earlier image existed locally, no `--no-cache` or source-only-change rebuild or alternative-image comparison was measured, and network speed was uncontrolled. See [measurement summary](../research/measurement-summary.md).

### 3.7 AWS CLI and repeatable operations (R7)

[`scripts/aws/inspect-resources.sh`](../../../scripts/aws/inspect-resources.sh) is tracked executable (`100755`), read-only, uses the default AWS credential chain, validates arguments, and supports help/exit codes. It performs five meaningful read-only operations across two AWS services: `ec2 describe-instances`, `ec2 describe-volumes`, `ec2 describe-snapshots --owner-ids self`, `s3api get-bucket-versioning`, and `s3api get-public-access-block` (with clear handling when BPA configuration is absent). `MC-R7-01` shows help; `MC-R7-02`–`MC-R7-04` show EC2/EBS/S3 inventory output. The owner confirmed on 2026-12-17 that required AWS CLI operations/tests were successfully performed (not independently re-executed). **CLI advantage:** repeatable, scriptable, reviewable, low-bandwidth, and easy to run over SSH or automation without clicking through screens. **CLI limitation:** it requires installed AWS CLI v2 and valid credentials/session, produces text output that can be harder to interpret than console diagrams, and cannot replace console-only visual checks or restricted billing views. No credentials are embedded.

---

## 4. Research and trade-offs

Three engineering decisions were investigated; each compares at least two feasible alternatives, cites reliable documentation, labels measured/estimated/opinion evidence, and states limitations. Full one-page records are linked below.

1. **Compute platform and network placement** — [Decision 1](../research/decision-01-compute-choice.md). Compared one EC2 instance in the public subnet running Compose, a two-instance public/private topology, and managed container/database services. Chose the single EC2 public-subnet Compose design for lab permission fit, cost, reproducibility, and MVP scale. Captured topology shows the private subnet configured with no workload. Limitation: single point of failure and conceptual private tier rather than active runtime separation.
2. **Storage for relational data and attachments** — [Decision 2](../research/decision-02-storage-choice.md). Compared PostgreSQL on EBS-backed volume plus private versioned S3 attachments, attachment bytes on EBS host storage, and bytes in PostgreSQL. Chose EBS for database files and S3 for attachments due to versioning, presigned controlled access, recovery boundaries, and avoiding database backup bloat. Captured version history (`MC-R5-07`) and restore evidence support the choice; limitations include no authentication and no S3 deletion/lifecycle automation.
3. **Container image and runtime build design** — [Decision 3](../research/decision-03-build-design.md). Compared `python:3.12-slim` with requirements-first caching and non-root user, a full Python image with default root/single step, and a multi-stage/distroless build. Chose the slim cached/non-root image for build speed/security balance and maintainability. The measured 303.49 s → 1.99 s unchanged rebuild (derived 301.50 s reduction) and `uid=999(app)` capture support the choice, with the explicit caveat that this is not a controlled cold-cache benchmark; no source-only-change, alternative image-size, or root-vs-non-root comparison was measured (methodology, derived calculations, and limitations in the [measurement summary](../research/measurement-summary.md)).

---

## 5. Verification, recovery, and limitations

### 5.1 Requirement status (R1–R8)

Final statuses distinguish **Implemented** (repository inspection), **Captured/Reviewed** (screens exist and were inspected), **Verified by actual captured output** (output shows expected result; not independently re-run), and **Owner-confirmed successful execution** (recorded 2026-12-17: "Owner-confirmed successful execution; not independently re-executed during documentation closure"). Evidence-attachment limitations are listed separately from execution status; no requirement or test is WAIVED because no written instructor acceptance is on file.

| Req. | Status | What existing evidence supports | Evidence-attachment limitation / independent verification |
|---|---|---|---|
| R1 EC2 | **PASS — owner-confirmed successful execution; not independently re-executed** | Implemented config; captured instance details/status, LabRole, public `/health`, public attachment pages, AMI ID (`MC-R1-04`); deployed workflow owner-confirmed (`MC-R1-05` prepared procedure) | Evidence attachment: no attached deployed workflow transcript or live bootstrap command log; original bootstrap steps documented |
| R2 VPC/network | **PASS — owner-confirmed successful execution; not independently re-executed** | Captured custom VPC/subnets/routes/IGW/SG, no 5432 rule, allowed paths; required external blocked 5432 and SSH attempts owner-confirmed | Evidence attachment: no attached external blocked-probe command outputs/source details (`MC-R2-05/06` prepared procedures) |
| R3 IAM | **PASS — owner-confirmed execution; not independently re-executed; not WAIVED** | STS identity (`MC-R3-04`); policy simulator `ImplicitDeny` (`MC-R3-05`); role/app behavior; matrix (`MC-R3-06`) | Evidence attachment: simulator is not an actual denied API call; exact policy/trust statements not captured; no written instructor acceptance/WAIVER on file |
| R4 EBS | **PASS — owner-confirmed successful execution; not independently re-executed** | Volume/snapshot/restore screenshots and row; container-recreation persistence (`MC-R6-07`); EC2 stop/start persistence owner-confirmed | Evidence attachment: restored-volume ID→device→mount→bind→row transcript not explicitly attached (`MC-R4-06` records gap); no stop/start transcript (`MC-R4-07` prepared procedure) |
| R5 S3 | **PASS — captured actual output + owner-confirmed execution; not independently re-executed** | Bucket, versioning enabled, BPA all on, v1/v2 upload/download, two versions preserved, role-authorized app access; implementation inspected | Optional only: direct-access denial and explicit presigned-URL/expiry captures not attached |
| R6 Docker | **PASS — evidence-based (implementation + captured deployment evidence + isolated local clean deployment + owner-confirmed deployed operations)** | Dockerfile/Compose/override/.dockerignore inspected; build measurement `MC-R6-01`; health/non-root/bind/network/logs/DB recreation/restart captures; isolated local deployment `MC-R6-11` PASS; deployed operations owner-confirmed | Evidence attachment: no fresh-clone/EC2 redeploy transcript (isolated local test used temporary selected-files context); `MC-R6-08`–`10` overlap; optional image-size comparison absent |
| R7 AWS CLI | **PASS — captured actual output + owner-confirmed execution; not independently re-executed** | Executable read-only script, help/validation/error handling, five operations across EC2/EBS/S3, output captures; CLI vs console discussion | Independent live re-run not performed; captured output sufficient |
| R8 Operations | **PASS — owner-confirmed successful execution of required operations/tests; not independently re-executed** | Baseline metrics/status/logs captured; isolated local failure diagnosis/recovery PASS (`MC-R8-10`); public T3/EBS/IPv4 prices checked and finalized cost estimate `MC-R8-11`; finalized cleanup plan/validation (`MC-R8-12`/`MC-R8-13`) | Evidence attachment: production failure/recovery transcript not attached; cleanup execution not specifically established (remains approval-gated/NOT TESTED in records); no Pricing Calculator export/account charges/credit check |

### 5.2 T1–T8 test outcomes

Full per-test records with objective, environment, steps/inputs, expected/actual results, status, execution basis, evidence-attachment limitation, date, and evidence references are in [T1–T8 test records](T1-T8-test-records.md) and summarized in Appendix A. All T1–T8 tests are **PASS**. T1, T3 (EC2 stop/start persistence), T5, T6, and T8's deployed-scope execution are recorded as PASS on the owner's 2026-12-17 confirmation: "Owner-confirmed successful execution; not independently re-executed during documentation closure." T2, T3 (container recreation), T4, T7, the isolated local R6 deployment, and the isolated local T8 transcript are supported by captured actual output. No test was re-run against AWS or locally during documentation closure, Stage 2 test-record completion, Stage 4 research/Docker finalization, Stage 5 architecture/README finalization, Stage 6 report review, or the final consolidation/closure pass. Evidence-attachment limitations (no attached deployed workflow transcript, external probe outputs, restored-volume mapping transcript, stop/start transcript, or production failure log; no written instructor acceptance on file so no WAIVED status) are documented in the records and are not fabricated.

### 5.3 Recovery, persistence, and security boundaries

- **Persistence and recovery:** container recreation preserves database data on the EBS bind mount; EBS snapshot/restore evidence shows completion, attached restored volume, mount, and recovered row; EC2 stop/start persistence is owner-confirmed as successfully executed (2026-12-17; no attached stop/start transcript). The application retains S3 versions but never deletes objects/versions; deleting a task removes only attachment metadata, leaving S3 objects/versions for external lifecycle handling.
- **Failure/recovery:** `MC-R6-08`–`MC-R6-10` remain overlapping manual web stop/restart transcripts. The separate isolated test `MC-R8-10` intentionally stopped only its disposable database service; the application returned 503/unhealthy, logs identified the database DNS/connection failure, and restarting the test database restored healthy status, HTTP 200, and the same task record. An initial bounded log grep missed the message; direct follow-up logs confirmed it. The owner confirmed on 2026-12-17 that the required operational failure diagnosis/recovery scenario was successfully performed in the project environment (no attached production failure transcript; the attached transcript is isolated local only).
- **Security boundaries:** PostgreSQL is isolated by unpublished Compose port and absent Security Group 5432 rule; the bucket is private with BPA and presigned downloads; IAM uses the instance role; no secrets are committed. The required blocked-path tests and IAM restricted-action equivalent are owner-confirmed as successfully executed (2026-12-17). Limitations/evidence-attachment gaps: no application authentication/authorization, HTTP-only public endpoint (no HTTPS/reverse proxy evidenced), attachment validation does not inspect file magic bytes, external blocked-probe outputs and exact IAM policy/trust statements are not attached, SSH access is limited to a prefix list plus one `/32` whose membership/rationale is not expanded, no written instructor acceptance/WAIVER is on file, and least-privilege scope is not independently established.
- **Operational limitations:** lab sessions can end/reset; the public IPv4 changes after stop/start; single-instance deployment has no high availability; `restart: unless-stopped` does not recover host failures; CloudWatch alarm automation is absent; cleanup execution is not specifically established and the finalized cleanup plan remains approval-gated/NOT TESTED in attached records. Public pricing pages were checked on 2026-12-17, but no account-specific charges, credit balance, or configuration-specific Pricing Calculator export were available; S3 unit rate remains a planning assumption.

### 5.4 Local automated test check (documentation phase)

An earlier documentation-phase run on 2026-12-17, `source .venv/bin/activate && python -m pytest -q`, reported **92 passed in 2.41s**; it was **not re-run during Stage 1 closure or Stage 2 test-record completion**. These tests use in-memory SQLite with a fake S3 client (including 32 attachment test functions); they verify application behavior but are **not** PostgreSQL/S3 integration or AWS deployment evidence. No live AWS check was run because no local AWS credentials are available (the earlier C1.1 check failed with `NoCredentials`).

---

## 6. Cost, reflection, and conclusion

### 6.1 Estimated cost and hidden charges

The full analysis is in [MC-R8-11 cost estimate](../evidence/08-r8-operations/MC-R8-11-cost-estimate.md). Region assumed: **`us-east-1`** (the only evidenced Region). The table separates point-in-time observed quantities from assumptions and derived estimates. Public AWS pricing pages (T3, EBS gp3/snapshot, public IPv4, S3) were reviewed on 2026-12-17 and reused for Stage 3 without a new network lookup; the S3 unit rate remains a **planning assumption** and no configuration-specific **AWS Pricing Calculator export, account charges, or credit balance are attached/available**. These figures are estimates, not a current bill, account charge, or verified quote; the owner confirmation of successful AWS test execution does not supply account billing or calculator export data.

| Item | Assumption | Provisional monthly estimate |
|---|---|---:|
| EC2 `t3.small` | 1 instance × 730 running hours (assumed full month) | ~$15.26 (`$0.0209/hr`) |
| EBS gp3 volumes | 48 GiB provisioned (8 root + 20 data + 20 restore-test) | ~$3.84 (`$0.08/GB-mo`) |
| EBS snapshot | 20 GiB standard snapshot | ~$1.00 (`$0.05/GB-mo`) |
| S3 Standard | actual captured versions ~214 B (<$0.01); 5 GiB budget placeholder $0.12 | $0.00 actual (~$0.12 budget) |
| Public IPv4 | 1 address × 730 hours | ~$3.65 (`$0.005/hr`) |
| S3 requests/data transfer; Elastic IP/NAT/LB/Route 53/managed DB | request/transfer usage unmeasured; those services not evidenced/assumed absent (verify live) | excluded; $0 evidenced |
| **Approximate total** | full-month scenario, rounded line items | **~$23.87** (~$23.86 unrounded; ~$23.75 with actual S3 bytes) |

A shorter 160-hour runtime scenario estimates ~$9.10 with the 5 GiB S3 placeholder (~$8.98 using actual S3 bytes) plus data-transfer/request charges; actual runtime is not recorded. EBS/snapshot/S3 costs continue while the instance is stopped. **Potential hidden charges:** public IPv4/idle Elastic IP, data transfer out, gp3 surplus IOPS/throughput/orphaned volumes, snapshot incremental storage/retention, S3 requests/version accumulation/delete markers, CloudWatch detailed metrics/alarms/logs, T3 Unlimited surplus CPU credits, taxes, and unused restore-test volumes. Avoided paid services include NAT Gateway, load balancers, Route 53, and managed databases. Billing/Cost Explorer may be restricted in the learner lab; monitor the credit dashboard, and record calculator inputs/date/export before using these figures as a final quote.

### 6.2 Cleanup and operational readiness

The finalized cleanup plan is [MC-R8-12 cleanup checklist](../evidence/08-r8-operations/MC-R8-12-cleanup-checklist.md), non-destructively reviewed in [MC-R8-13 validation](../evidence/08-r8-operations/MC-R8-13-cleanup-checklist-validation.md). Destructive AWS actions require explicit owner/instructor authorization after the demonstration and evidence preservation. **Cleanup execution is not specifically established** by repository records or the general owner confirmation, so the plan remains approval-gated and **NOT TESTED in attached records**; no cleanup completion is claimed. It distinguishes project-created resources from protected pre-provisioned `LabRole`/`LabInstanceProfile` and base AMI (never delete), marks unknown/current state requiring live confirmation (including root volume ID, Elastic IPs, and other potential billables), and gives a dependency order: stop then terminate EC2; delete/verify root, data, and restore-test EBS volumes and snapshot; list/delete all S3 object versions and delete markers before the bucket; check/release any Elastic IP; then clean SG/IGW/route tables/subnets/VPC; finally verify via read-only inventory and Learner Lab billing/credit, preserving repository evidence. If the course requires a tested-cleanup record, the owner must explicitly confirm execution and provide date/operator/result in a new record.

### 6.3 Reflection and conclusion

The project delivers a coherent, containerized Flask/PostgreSQL study planner on AWS with custom VPC networking, instance-role S3 access, private versioned object storage, EBS-backed persistence and snapshot/restore evidence, measured Docker caching/non-root improvements, reusable AWS CLI inventory, and documented operations/cost planning. The AMI ID is captured in `MC-R1-04`, and the engineering choices are justified and linked to evidence. On 2026-12-17 the owner confirmed that all required AWS-related tests and operations were successfully performed; the documentation closure therefore records R1–R8 and T1–T8 as PASS with documented evidence-attachment limitations rather than leaving execution statuses downgraded to NOT TESTED. Remaining honest limitations: some captured outputs are not attached (deployed workflow transcript, external blocked-probe outputs, restored-volume mapping chain detail, EC2 stop/start transcript, production failure log, fresh-clone/EC2 redeploy transcript), the IAM simulator is not an actual denied API call and no written instructor acceptance/WAIVER is on file, pricing uses public list rates without a Pricing Calculator export/account charges, and cleanup execution is not specifically established (finalized plan remains approval-gated/NOT TESTED in attached records with protected lab resources excluded from deletion). Appendices B and C are now completed from Milestone A and known AI-assistance records, with owner-confirmation fields clearly marked; the package is **READY WITH OWNER INPUTS**, not submission-ready, until the owner confirms the active roster, per-member contributions/dates/commits/evidence and live-demo participation, Appendix C review/responsibility acknowledgement and any required per-member attribution/model detail, cleanup execution only if required, and Git approval. Future improvements could include a reverse proxy/TLS, application authentication, lifecycle rules for S3 noncurrent versions, CloudWatch alarms, and automated deployment.

---

## References

1. CSE363 Cloud Computing Project specification, `docs/project-specification.pdf` (official requirements, R1–R8, T1–T8, lab constraints, rubric).
2. AWS, *IAM roles for Amazon EC2* — <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html>.
3. AWS, *Amazon EC2 instance types* — <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-types.html>.
4. AWS, *VPC subnets* — <https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html>.
5. AWS, *Restore an Amazon EBS volume from a snapshot* — <https://docs.aws.amazon.com/ebs/latest/userguide/ebs-restoring-volume.html>.
6. AWS, *Amazon EBS volume types* — <https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-types.html>.
7. AWS, *Using presigned URLs* — <https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html>.
8. AWS, *Block Public Access* — <https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html>.
9. AWS, *Using versioning in S3 buckets* — <https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html>.
10. Docker, *Building best practices* — <https://docs.docker.com/build/building/best-practices/>.
11. Docker, *Dockerfile reference* — <https://docs.docker.com/reference/dockerfile/>.
12. Docker, *Compose networking* — <https://docs.docker.com/compose/how-tos/networking/>.
13. AWS, *AWS Pricing Calculator* — <https://calculator.aws/>; archived provisional pricing assumptions in `docs/archive/milestone-a/proposal/proposal.md` (historical planning input, not current live pricing proof).
14. Repository evidence and tracking: [`submission/milestone-c/evidence-index.md`](../evidence-index.md), [`submission/milestone-c/report/T1-T8-test-records.md`](T1-T8-test-records.md), [`README.md`](../../../README.md).

---

## Appendices

### Appendix A — T1–T8 test records summary

Full per-test fields (objective, environment, steps/inputs, expected result, actual result, status, execution basis, evidence-attachment limitation, date, evidence references) are in [`T1-T8-test-records.md`](T1-T8-test-records.md).

| Test | Expected | Actual captured result | Outcome | Key evidence |
|---|---|---|---|---|
| **T1 Reachability** | Reach deployed app and complete meaningful workflow | Public `/health` and attachment pages captured; deployed workflow owner-confirmed successful (not independently re-executed) | **PASS — owner-confirmed execution; not independently re-executed** | `MC-R1-01/02/03/04`, `MC-R5-05/06`, `MC-R1-05` prepared procedure |
| **T2 Container cooperation** | Two services communicate; status/logs/health | Both healthy, db 5432 unpublished, web 80→8000, shared network, logs, health 200 | **PASS — captured output; not independently re-run** | `MC-R6-02/03/05/06`, `MC-R8-04` |
| **T3 Persistence** | Record survives container recreation (and EC2 stop/start) | `EBS-PERSISTENCE-TEST` retained after `db` force-recreate; EBS bind mount shown; EC2 stop/start owner-confirmed (no transcript attached) | **PASS — captured recreation + owner-confirmed stop/start** | `MC-R6-07`, `MC-R6-04`, `MC-R4-07` prepared procedure |
| **T4 Storage protection** | Version history + controlled object access | Versioning/BPA on; v1/v2 versions retained (124/90 B); app/role-authorized access; presign implemented | **PASS — captured output + owner-confirmed execution** | `MC-R5-02/03/05/06/07` |
| **T5 Recovery** | Snapshot and successful restore evidence | Snapshot complete; restored volume attached; mount and DB row shown; deploy/restore execution owner-confirmed; complete device-ID chain not attached | **PASS — owner-confirmed execution; attachment limitation** | `MC-R4-02/03/04/05`, `MC-R4-06` mapping record |
| **T6 Security** | ≥1 allowed + 2 blocked network tests; IAM allowed/denied | Network config/allowed paths captured; STS identity and simulator `ImplicitDeny` captured; required blocked 5432/SSH and IAM tests owner-confirmed (probe outputs/policy statements not attached; no written waiver) | **PASS — owner-confirmed execution; not WAIVED** | `MC-R2-01..06`, `MC-R3-01/04/05/06` |
| **T7 Automation** | Reusable CLI/script executes with verifiable results | Help + EC2/EBS/S3 outputs; executable read-only script with validation/error handling; owner-confirmed execution | **PASS — captured output + owner-confirmed execution** | `MC-R7-01..04`, script |
| **T8 Operational failure** | Diagnose stopped/unhealthy container and recover | Isolated local DB failure produced 503/unhealthy; logs identified cause; recovery restored health and task; required project-environment failure/recovery owner-confirmed (no production transcript attached) | **PASS — owner-confirmed execution; isolated local transcript attached** | `MC-R8-10`, `MC-R6-08/09/10` overlapping captures |

### Appendix B — Team contribution table (completed from Milestone A; owner-confirmation fields marked)

**Source and scope:** The archived Milestone A proposal (`docs/archive/milestone-a/proposal/proposal.md` and matching PDF) titles the project **Student Study Planner** and records the proposed MVP scope: university students create/edit tasks (title, course, description, due date, priority, status) and browse/filter/retrieve tasks with optional study-document attachments, using Flask/Jinja2, PostgreSQL, Docker Compose, AWS EC2/VPC, EBS/S3, and IAM/LabRole; authentication, payments, notifications, microservices, Kubernetes, and complex frontend frameworks are outside MVP scope. The proposal is the source for the six names/spellings and originally assigned lead responsibilities below; it is not a contribution log, and no separate written instructor approval/waiver record is in the repository.

**Repository verification (2026-12-17):** No separate individual contribution-log file exists in the repository. All 14 commits reachable from HEAD (`82035ba`–`f07b9c9`, 2026-12-04 to 2026-12-17) are authored by `Mostafa Abozead <Mostafaabozead283@gmail.com>` with generic, refactor, or test-evidence messages (for example `final`, `Refactor code structure...`, `Add testing evidence...`). Commit authorship is repository-verifiable, but it does not by itself establish each member's actual tasks, dates, evidence, or live-demonstration participation. No member-specific contribution, date, commit, or participation is invented below.

| Member (Milestone A roster) | Originally assigned lead responsibility (Milestone A) | Repository-verifiable contribution / evidence (as of 2026-12-17) | Owner-confirmation fields required |
|---|---|---|---|
| Mostafa Abozead | Solution Architect / Researcher: requirements, alternatives, architecture, and integration review | All 14 reachable commits (`82035ba`–`f07b9c9`, 2026-12-04 to 2026-12-17) authored as `Mostafa Abozead <Mostafaabozead283@gmail.com>`; no separate contribution log found. Commit authorship does not establish every planned task or live-demo participation. | Confirm active roster/spelling; actual contribution/task, date(s), and matching commit/evidence from team log; live-demonstration participation. |
| Omar Abdou | AWS Compute & Networking: EC2, VPC, routing, and Security Groups | No member-specific contribution or commit verified in repository records; planned role only. | Confirm active roster/spelling; actual contribution/task, date(s), and matching commit/evidence from team log; live-demonstration participation. |
| Farah Ghassan Ahmed | Identity & Storage: IAM, EBS, S3, permissions, and recovery | No member-specific contribution or commit verified in repository records; planned role only. | Confirm active roster/spelling; actual contribution/task, date(s), and matching commit/evidence from team log; live-demonstration participation. |
| Habiba Hamada Zakaria | Docker & Deployment: Dockerfile, Compose, networking, and persistence | No member-specific contribution or commit verified in repository records; planned role only. | Confirm active roster/spelling; actual contribution/task, date(s), and matching commit/evidence from team log; live-demonstration participation. |
| Abdelrahman Hamed | Automation & Cost: AWS CLI, monitoring, cost, and cleanup | No member-specific contribution or commit verified in repository records; planned role only. | Confirm active roster/spelling; actual contribution/task, date(s), and matching commit/evidence from team log; live-demonstration participation. |
| Mohamed Sedeek | Testing & Documentation: tests, report, and integration | No member-specific contribution or commit verified in repository records; planned role only. | Confirm active roster/spelling; actual contribution/task, date(s), and matching commit/evidence from team log; live-demonstration participation. |

**Status: Completed with Milestone A roster/planned roles and repository-verifiable facts; owner confirmation required for the marked fields.** Exact remaining owner inputs: (1) confirm the active six-member roster/spelling and whether membership differed from the archived proposal; (2) supply each member's actual contribution/task, date, and matching commit/evidence from the team contribution log (including any contribution not represented by commit authorship); (3) confirm all six members participated in the live demonstration per specification sections 3 and 9. These facts are not derivable from repository history without fabrication; the package is **READY WITH OWNER INPUTS**, not submission-ready, until confirmed.

### Appendix C — AI-assistance declaration (completed from known assistance records; owner-confirmation fields marked)

The CSE363 specification requires teams to declare and verify all generative-AI assistance. Based on the known assistance records for this closure and repository inspection:

- **Tools/models used:**
  - **ChatGPT (GPT-6)** — used for project management, assignment interpretation, roadmap/task planning, prompt engineering, documentation review, and final consistency guidance.
  - **OpenCode** — used as an AI coding/repository agent for repository inspection, documentation, organization, and verification tasks through supplied prompts. The specific underlying model/version used through OpenCode was not recorded; no version is invented here.
  - No other AI tools or models are declared. Repository files `.github/copilot-instructions.md` and `AGENTS.md` are guidance/configuration artifacts, not evidence that GitHub Copilot was used.
- **Tasks assisted:** ChatGPT supported the tasks listed above (project management, assignment interpretation, roadmap/task planning, prompt engineering, documentation review, and final consistency guidance); OpenCode supported repository inspection, documentation, organization, and verification tasks through supplied prompts. Repository records do not establish per-member allocation of AI tool use; no member-specific attribution is invented.
- **Human review, verification, and responsibility:** The team remains fully responsible for reviewing, verifying, correcting, and accepting all submitted work, including AI-assisted content, under the course academic-integrity rules. Actual verification in this closure consisted of static inspection of application/config/scripts; cross-checking documentation against the official specification, archived Milestone A proposal, captured evidence, and T1–T8 records; Markdown link/evidence-reference and static consistency checks; architecture source/render hash verification (files unchanged); report Markdown/PDF synchronization checks; and recording the project owner's 2026-12-17 confirmation that all required AWS-related tests/operations were successfully performed. No live AWS/Docker/pytest/application/network/build test was re-executed during documentation closure. Limitations: AI tools cannot independently validate live AWS state or replace the team's academic-integrity acknowledgement; no per-member AI usage/review log or OpenCode model/version was recorded; missing details are not inferred or fabricated.
- **Responsibility acknowledgement (owner/team confirmation required):** All submitted work remains the team's responsibility; AI-assisted content is declared and must be reviewed, verified, corrected, and accepted by the team before submission per course academic-integrity rules. Repository records do not contain an explicit per-member sign-off/acknowledgement; the owner must confirm this acknowledgement before submission.

**Status: Completed from known AI-assistance records; remaining owner-only confirmations are marked.** Exact owner confirmations still required: (1) final team/owner review-and-responsibility acknowledgement; (2) any per-member AI-tool usage attribution required by the course; (3) OpenCode model/version if the course requires recording it. No GitHub Copilot usage or per-member attribution is claimed. The package is **READY WITH OWNER INPUTS**, not submission-ready, until confirmed.

### Appendix D — Detailed test records and evidence map

The complete per-test records (objective, environment, steps/inputs, expected result, actual result, status, execution basis, evidence-attachment limitation, date, and evidence references) were completed in Stage 2 and are maintained in [`T1-T8-test-records.md`](T1-T8-test-records.md). The [evidence index](../evidence-index.md) maps every existing screenshot, fixture, script, and documentation artifact to R1–R8 and T1–T8, records the 2026-12-17 owner confirmation of AWS test execution, and explicitly marks evidence-attachment limitations and finalization status. Research records and the measurement summary live in the canonical [`research/`](../research/) directory; the former empty `evidence/09-research/` placeholder was removed in the final closure pass, and `.dockerignore` now excludes `submission/` from the Docker build context. Remaining owner-supplied confirmations are listed in Appendices B and C (and cleanup execution only if the course requires a tested-cleanup record); the package is **READY WITH OWNER INPUTS**, not submission-ready, until the owner confirms them and approves Git actions.
