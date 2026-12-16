# Student Study Planner — Milestone C Final Technical Report

**Course:** CSE363 Cloud Computing Project

**Deliverable:** Milestone C — final technical report and documentation package

**Date compiled:** 2026-12-17 (evidence captures dated 2026-12-16 where recorded)

**Team:** Mostafa Abozead; Omar Abdou; Farah Ghassan Ahmed; Habiba Hamada Zakaria; Abdelrahman Hamed; Mohamed Sedeek *(names and lead areas recorded in the archived Milestone A proposal; active membership and contribution details must be confirmed by the owner — see Appendix B)*

**Evidence status:** Documentation package completed from repository artifacts, operator-captured screenshots/logs, and the supplied QA review. No live AWS action was performed and no AWS state was independently re-validated during documentation. Missing evidence and unverified runtime claims are marked explicitly throughout.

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

*Figure 1. As-built architecture from captured evidence ([editable DOT source](../final/Milestone-C-Architecture.dot)). Solid elements are evidenced as deployed; dashed elements are conceptual/restored-state or not deployed. The private subnet is configuration only and hosts no workload.*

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

The captured instance is `i-07cebb64a1b4a26b3`, `t3.small`, `us-east-1a` in `us-east-1`, running with system and instance checks `ok` (`MC-R1-01`, `MC-R1-02`, `MC-R8-01`). Public `/health` returned `{"status":"ok","database":"connected"}` (`MC-R1-03`). The `t3.small` size is a cost-conscious small-instance choice for two light containers; the instance role profile is `LabInstanceProfile`/`LabRole` (`MC-R3-01`). The **AMI ID was not captured**, and a live bootstrap transcript was not recorded; the following bootstrap procedure is reconstructed from the repository's documented configuration and must not be represented as an observed command log:

1. Launch a Linux EC2 instance in the public subnet with the pre-provisioned lab instance profile; attach the separately created EBS data volume in the same Availability Zone.
2. Install Docker Engine and the Docker Compose plugin; install Git and AWS CLI v2 if not present.
3. Clone this repository; create and mount the filesystem for the data volume at `/mnt/study-data`.
4. Create `/mnt/study-data/postgres` and set the environment file (`.env` from `.env.example`) with database settings and `EBS_DATA_DIR=/mnt/study-data/postgres`; configure non-secret S3 settings (`S3_BUCKET_NAME`, `AWS_REGION`); never commit `.env` or credentials.
5. Run `docker compose -f compose.yaml -f compose.ec2.yaml up -d --build`; confirm `docker compose ... ps` shows `db` healthy and `web` healthy and `curl http://127.0.0.1/health` returns 200.

The Security Group permits HTTP 80 from anywhere for the public demo and SSH 22 only from a prefix list and one `/32` source; it has no database port rule. The prefix-list identity and project-rule rationale are not expanded in the capture. A public task create/update/retrieve workflow on the deployed endpoint is not fully captured; see T1/Gaps.

### 3.2 VPC, subnets, and network isolation (R2)

`MC-R2-01`–`MC-R2-04` establish custom VPC `10.20.0.0/16`, public subnet `10.20.1.0/24` (`us-east-1a`, public route table, default `0.0.0.0/0` route to `igw-003ea406b77452827`), private subnet `10.20.2.0/24` (`us-east-1a`, local `10.20.0.0/16` route only), and Security Group `sg-0c87bae3546ee0684` with HTTP 80, two restricted SSH sources, and no 5432 ingress. The private subnet has no Internet route and no NAT Gateway; it hosts no workload because an instance without an internet path cannot pull images/packages directly. Database isolation relies on two layers: no published Compose port and no Security Group 5432 ingress rule. Allowed paths are shown by public `/health` (`MC-R1-03`) and internal Compose/database health (`MC-R6-02`). **Blocked-path tests (external 5432 attempt and unauthorized SSH attempt) are missing**, so R2/T6 are not fully verified.

### 3.3 IAM and access control (R3)

`MC-R3-01` shows `LabRole` attached through `LabInstanceProfile` with seven policies, including three customer-managed Vocational Lab policies; policy actions are truncated and not readable in the capture. `MC-R3-02` is byte-identical to `MC-R3-01`; `MC-R3-03` shows the global IAM policy list, not role details. `MC-R3-04` captures an STS caller identity showing an assumed `LabRole` session associated with the instance at capture time. `MC-R3-05` captures `simulate-principal-policy` returning `ImplicitDeny` for the restricted `iam:CreateUser` action. It is a simulator result, not an actual denied API request; the specification's fallback for operations restricted by the lab makes this a reasonable equivalent, subject to instructor acceptance. No IAM mutation was attempted. Exact policy JSON/trust-policy details remain unavailable, so least-privilege scope is not independently established. The application uses boto3's default credential provider chain (no static keys or public ACLs). Observed allowed behavior includes S3 object/version access via role-authorized application flows and CLI inventory (`MC-R5-05`–`MC-R5-07`, `MC-R7-02`–`MC-R7-04`). The [IAM permission matrix](../evidence/03-r3-iam/MC-R3-06-permission-matrix.md) distinguishes these observations and limits.

### 3.4 EBS persistent storage and recovery (R4)

The data volume `vol-026424a47d8678b69` is a separate 20 GiB gp3 volume attached to the instance (device `/dev/sdf`, visible as `/dev/nvme1n1`), mounted at `/mnt/study-data` (XFS), and bind-mounted to `/var/lib/postgresql/data` via `compose.ec2.yaml` (`MC-R4-01`, `MC-R6-04`). The base Compose file uses a Docker named volume (`postgres_data`) locally; the EC2 override replaces that mount with the EBS host directory. **Storage layers:** the container writable layer is ephemeral; Docker named volumes persist on the host under Docker management; an EBS-backed bind mount persists outside the container lifecycle on a separate block device that can be snapshotted/restored independently.

Snapshot `snap-055ff8d0859a2e24e` (20 GiB) completed 100%, restored volume `vol-09af7c0a174d357f0` attached, the mount showed a 20 GiB filesystem, and the restore-test database contained `EBS-PERSISTENCE-TEST` (`MC-R4-02`–`MC-R4-05`). The restore mount screenshot shows two 20 GiB devices without an explicit volume-ID-to-device mapping. The required complete volume-ID→NVMe serial/device→mount→Docker bind mount→restored database row chain is therefore **INCONCLUSIVE**; `MC-R4-06` records the gap and read-only procedure. Container recreation persistence passed (`MC-R6-07`). `MC-R4-07` records the EC2 stop/start procedure as **NOT TESTED** because it requires explicit owner approval; no production instance was stopped.

### 3.5 S3 object storage, versioning, and protected sharing (R5)

The bucket was created in `us-east-1`, versioning is `Enabled`, and Block Public Access is `On` with all four settings enabled and no bucket policy (`MC-R5-01`–`MC-R5-03`). Fixtures `s3-test-v1.txt` (90 bytes) and `s3-test-v2.txt` (124 bytes) were uploaded in sequence through the task detail page, with download observed (`MC-R5-05`, `MC-R5-06`). `MC-R5-07` shows two versions for `tasks/1/attachment` (124-byte latest, 90-byte previous) and `PASS: Previous S3 version is preserved`. The application stores only metadata in PostgreSQL (`TaskAttachment`), uses a stable key per task, validates allowed extensions/declared MIME types, enforces configurable size limits, redirects downloads to presigned GET URLs (default 300 s; maximum 604800 s), and never calls S3 deletion APIs. S3 configuration is optional at startup so normal task pages work without it. No unauthenticated direct-object denial or explicit presigned-URL string capture exists; those are optional strengthening items, not required T4 gaps. S3 is used for files because objects are content blobs benefiting from versioning/presigned access without bloating relational backups; EBS is used for PostgreSQL files needing block-level database I/O and snapshot recovery.

### 3.6 Docker and multi-container deployment (R6)

`Dockerfile` uses `python:3.12-slim`, copies `requirements.txt` before application source for dependency-layer caching, creates/switches to non-root `app` (`uid=999`), exposes 8000, and runs Gunicorn with 2 workers. `.dockerignore` excludes VCS, caches, secrets, docs, tests, and local data. `compose.yaml` defines `web` (Flask/Gunicorn, host port 80→8000 in EC2 override, health check, `restart: unless-stopped`) and `db` (`postgres:16-alpine`, `pg_isready` health check, named volume locally, unpublished 5432, restart policy). `.env.example` has safe placeholders and no secrets. Existing deployment captures cover healthy services (`MC-R6-02`), non-root user (`MC-R6-03`), EBS bind mount (`MC-R6-04`), Compose network (`MC-R6-05`), logs (`MC-R6-06`), DB recreation persistence (`MC-R6-07`), and manual web stop/restart (`MC-R6-08`–`MC-R6-10`, overlapping captures). A separate isolated local test is recorded in `MC-R6-11`: temporary context built from selected current repository files, Compose build/start, both health checks, HTTP health, representative task create/update/detail/list, DB-container recreation persistence, logs, and named-volume configuration all passed. Only its uniquely named containers were stopped; its volume was retained. This was not a fresh Git clone, an EC2 redeploy, or a test of current production state.

**Measured build comparison (`MC-R6-01`):** first timed `docker compose build web` took **303.49 s**, with the dependency `pip install` layer fresh at **295.0 s**; repeating the unchanged build immediately afterward took **1.99 s**, with all Dockerfile steps reported `CACHED`. Image ID `sha256:6bf14be1...`, size 320,361,607 bytes (305.52 MiB), `linux/amd64`. This is an **initial timed build versus an unchanged cached rebuild, not a cold-cache benchmark**: the first build was already partially cached (`WORKDIR /app` CACHED), an earlier image existed locally, no `--no-cache` baseline was measured, and network speed was uncontrolled. See [measurement summary](../research/measurement-summary.md).

### 3.7 AWS CLI and repeatable operations (R7)

[`scripts/aws/inspect-resources.sh`](../../../scripts/aws/inspect-resources.sh) is tracked executable (`100755`), read-only, uses the default AWS credential chain, validates arguments, and supports help/exit codes. It performs five meaningful read-only operations across two AWS services: `ec2 describe-instances`, `ec2 describe-volumes`, `ec2 describe-snapshots --owner-ids self`, `s3api get-bucket-versioning`, and `s3api get-public-access-block` (with clear handling when BPA configuration is absent). `MC-R7-01` shows help; `MC-R7-02`–`MC-R7-04` show EC2/EBS/S3 inventory output. **CLI advantage:** repeatable, scriptable, reviewable, low-bandwidth, and easy to run over SSH or automation without clicking through screens. **CLI limitation:** it requires installed AWS CLI v2 and valid credentials/session, produces text output that can be harder to interpret than console diagrams, and cannot replace console-only visual checks or restricted billing views. No credentials are embedded.

---

## 4. Research and trade-offs

Three engineering decisions were investigated; each compares at least two feasible alternatives, cites reliable documentation, labels measured/estimated/opinion evidence, and states limitations. Full one-page records are linked below.

1. **Compute platform and network placement** — [Decision 1](../research/decision-01-compute-choice.md). Compared one EC2 instance in the public subnet running Compose, a two-instance public/private topology, and managed container/database services. Chose the single EC2 public-subnet Compose design for lab permission fit, cost, reproducibility, and MVP scale. Captured topology shows the private subnet configured with no workload. Limitation: single point of failure and conceptual private tier rather than active runtime separation.
2. **Storage for relational data and attachments** — [Decision 2](../research/decision-02-storage-choice.md). Compared PostgreSQL on EBS-backed volume plus private versioned S3 attachments, attachment bytes on EBS host storage, and bytes in PostgreSQL. Chose EBS for database files and S3 for attachments due to versioning, presigned controlled access, recovery boundaries, and avoiding database backup bloat. Captured version history (`MC-R5-07`) and restore evidence support the choice; limitations include no authentication and no S3 deletion/lifecycle automation.
3. **Container image and runtime build design** — [Decision 3](../research/decision-03-build-design.md). Compared `python:3.12-slim` with requirements-first caching and non-root user, a full Python image with default root/single step, and a multi-stage/distroless build. Chose the slim cached/non-root image for build speed/security balance and maintainability. The measured 303.49 s → 1.99 s unchanged rebuild and `uid=999(app)` capture support the choice, with the explicit caveat that this is not a controlled cold-cache benchmark and no alternative image-size comparison was measured.

---

## 5. Verification, recovery, and limitations

### 5.1 Requirement status (R1–R8)

Statuses distinguish **Implemented** (repository inspection), **Captured/Reviewed** (screens exist and were inspected), **Verified by actual captured output** (output shows expected result; not independently re-run), and **Missing / not independently re-run**.

| Req. | Status | What existing evidence supports | Missing / not independently re-run |
|---|---|---|---|
| R1 EC2 | **Partial** | Instance details/status, LabRole, public `/health`, public attachment page; T1 procedure prepared in `MC-R1-05` | Current endpoint needed to run create/update/retrieve workflow; AMI ID/bootstrap evidence |
| R2 VPC/network | **Partial** | Custom VPC/routes/SG and allowed paths; blocked-path procedures prepared in `MC-R2-05/06` | External TCP 5432 and unauthorized SSH tests remain NOT TESTED |
| R3 IAM | **Partial; restricted action simulated** | STS identity (`MC-R3-04`); policy simulator `ImplicitDeny` (`MC-R3-05`); role/app behavior; matrix documents limits | Simulation is not an actual denied API call; exact policy/trust statements unavailable; instructor acceptance may be needed |
| R4 EBS | **Partial** | Volume/snapshot/restore screenshots and row; container-recreation persistence; mapping and stop/start records `MC-R4-06/07` | Full restored-volume mapping INCONCLUSIVE; EC2 stop/start NOT TESTED (approval required) |
| R5 S3 | **Captured/reviewed; satisfied evidence** | Bucket, versioning enabled, BPA all on, v1/v2 upload/download, two versions preserved, role-authorized app access | Optional direct-access denial and explicit presigned-URL capture; live re-run |
| R6 Docker | **Isolated deployment verified** | Existing deployment evidence plus isolated local build/start/workflow/health/DB recreation/logs in `MC-R6-11` | Not a fresh Git clone or EC2 deployment; existing `MC-R6-08`–`10` overlap; image-size comparison optional |
| R7 AWS CLI | **Captured/reviewed; satisfied evidence** | Executable read-only script, help/validation/error handling, five operations across EC2/S3, output captures; CLI vs console discussion | Independent live re-run (not performed) |
| R8 Operations | **Partial** | Isolated failure diagnosis/recovery passed (`MC-R8-10`); public T3/EBS/IPv4 prices checked; cleanup checklist classified (`MC-R8-13`) | Cleanup NOT TESTED; no Pricing Calculator export/account charges; current AWS state unavailable |

### 5.2 T1–T8 test outcomes

Full per-test records with inputs, expected/actual results, outcome, date, and evidence links are in [T1–T8 test records](T1-T8-test-records.md) and summarized in Appendix A. No test was re-run against AWS during this closure pass. T1's deployed workflow and T6's two external blocked paths remain NOT TESTED. T8's isolated local failure diagnosis/recovery passed, while production was untouched. T2, T3 (container recreation), T4, T5 (with a mapping limitation), T7, and the new local R6/T8 tests are supported by captured actual output; screenshot presence alone is not treated as a complete functional PASS.

### 5.3 Recovery, persistence, and security boundaries

- **Persistence and recovery:** container recreation preserves database data on the EBS bind mount; EBS snapshot/restore evidence shows completion, attached restored volume, mount, and recovered row. EC2 stop/start recovery was not tested. The application retains S3 versions but never deletes objects/versions; deleting a task removes only attachment metadata, leaving S3 objects/versions for external lifecycle handling.
- **Failure/recovery:** `MC-R6-08`–`MC-R6-10` remain overlapping manual web stop/restart transcripts. The separate isolated test `MC-R8-10` intentionally stopped only its disposable database service; the application returned 503/unhealthy, logs identified the database DNS/connection failure, and restarting the test database restored healthy status, HTTP 200, and the same task record. An initial bounded log grep missed the message; direct follow-up logs confirmed it. No production service was affected.
- **Security boundaries:** PostgreSQL is isolated by unpublished Compose port and absent Security Group 5432 rule; the bucket is private with BPA and presigned downloads; IAM uses the instance role; no secrets are committed. Limitations: no application authentication/authorization, HTTP-only public endpoint (no HTTPS/reverse proxy evidenced), attachment validation does not inspect file magic bytes, SSH access is limited to a prefix list plus one `/32` whose membership/rationale is not expanded, and IAM denial/least-privilege verification is incomplete.
- **Operational limitations:** lab sessions can end/reset; the public IPv4 changes after stop/start; single-instance deployment has no high availability; `restart: unless-stopped` does not recover host failures; CloudWatch alarm automation is absent; cleanup was not executed. Public pricing pages were checked, but no account-specific charges or Pricing Calculator export were available; S3 unit rate remains a planning assumption.

### 5.4 Local automated test check (documentation phase)

On 2026-12-17, `source .venv/bin/activate && python -m pytest -q` reported **92 passed in 2.41s**. These tests use in-memory SQLite with a fake S3 client (including 32 attachment test functions); they verify application behavior but are **not** PostgreSQL/S3 integration or AWS deployment evidence. No live AWS check was run because no local AWS credentials are available (the earlier C1.1 check failed with `NoCredentials`).

---

## 6. Cost, reflection, and conclusion

### 6.1 Estimated cost and hidden charges

The full analysis is in [MC-R8-11 cost estimate](../evidence/08-r8-operations/MC-R8-11-cost-estimate.md). Region assumed: **`us-east-1`**. Provisional unit prices are carried from the archived Milestone A proposal and **must be refreshed by the owner in the current AWS Pricing Calculator**; they are not a current bill or verified quote.

| Item | Assumption | Provisional monthly estimate |
|---|---|---:|
| EC2 `t3.small` | 730 hours running | ~$15.18 |
| EBS gp3 volumes | 48 GiB (8 root + 20 data + 20 restore-test) | ~$3.84 |
| EBS snapshot | 20 GiB standard snapshot | ~$1.00 |
| S3 Standard | actual captured versions ~214 B (<$0.01); 5 GiB budget placeholder shown | $0.00 actual (~$0.12 budget) |
| Public IPv4 | 1 address × 730 hours | ~$3.65 |
| **Approximate total** | full-month scenario | **~$23.79** (~$23.67 with actual S3 bytes) |

A shorter 160-hour runtime scenario estimates ~$9.09. Storage costs continue while the instance is stopped. **Potential hidden charges:** public IPv4/idle Elastic IP, data transfer out, gp3 surplus IOPS/throughput, snapshot incremental storage/retention, S3 requests/version accumulation, CloudWatch detailed metrics/alarms/logs, taxes, and unused restore-test volumes. Avoided paid services include NAT Gateway, load balancers, Route 53, and managed databases. Billing/Cost Explorer may be restricted in the learner lab; monitor the credit dashboard.

### 6.2 Cleanup and operational readiness

The cleanup checklist is [MC-R8-12 cleanup checklist](../evidence/08-r8-operations/MC-R8-12-cleanup-checklist.md) and is **NOT TESTED**: destructive AWS actions require explicit owner/instructor authorization after the demonstration and evidence preservation. It covers stopping/terminating the instance, removing project EBS volumes/snapshot, deleting all S3 object versions before the bucket, cleaning VPC/IGW/subnets/SG, not deleting pre-provisioned `LabRole`, and verifying billing/no remaining project resources.

### 6.3 Reflection and conclusion

The project delivers a coherent, containerized Flask/PostgreSQL study planner on AWS with custom VPC networking, instance-role S3 access, private versioned object storage, EBS-backed persistence and snapshot/restore evidence, measured Docker caching/non-root improvements, reusable AWS CLI inventory, and documented operations/cost planning. The engineering choices are justified and evidence is linked, but several requirement proofs remain incomplete and are not hidden: AMI/bootstrap capture, two blocked network paths, IAM identity/denial/least-privilege detail, EC2 stop/start persistence, clean deployment, diagnosed failure recovery, live price verification, and tested cleanup. Future work should close those evidence gaps rather than add unrequested services: for example, add a reverse proxy/TLS, application authentication, lifecycle rules for S3 noncurrent versions, CloudWatch alarms, and automated deployment after core verification is complete.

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
11. Docker, *Compose networking* — <https://docs.docker.com/compose/how-tos/networking/>.
12. AWS, *AWS Pricing Calculator* — <https://calculator.aws/>; archived provisional pricing assumptions in `docs/archive/milestone-a/proposal/proposal.md` (historical planning input, not current live pricing proof).
13. Repository evidence and tracking: [`submission/milestone-c/evidence-index.md`](../evidence-index.md), [`submission/milestone-c/report/T1-T8-test-records.md`](T1-T8-test-records.md), [`README.md`](../../../README.md).

---

## Appendices

### Appendix A — T1–T8 test records summary

Full per-test fields (goal, inputs/steps, expected, actual, outcome, date, evidence links) are in [`T1-T8-test-records.md`](T1-T8-test-records.md).

| Test | Expected | Actual captured result | Outcome | Key evidence |
|---|---|---|---|---|
| **T1 Reachability** | Reach deployed app and complete meaningful workflow | Public `/health` and attachment workflow shown; owner procedure in `MC-R1-05` not run (current endpoint unavailable) | **Partial — NOT TESTED** | `MC-R1-03`, `MC-R5-05/06`, `MC-R1-05` |
| **T2 Container cooperation** | Two services communicate; status/logs/health | Both healthy, db 5432 unpublished, web 80→8000, shared network, logs, health 200 | **PASS (captured; not independently re-run)** | `MC-R6-02/03/05/06`, `MC-R8-04` |
| **T3 Persistence** | Record survives container recreation | `EBS-PERSISTENCE-TEST` retained after `db` force-recreate; EBS bind mount shown | **PASS for container recreation** | `MC-R6-07`, `MC-R6-04` |
| **T4 Storage protection** | Version history + controlled object access | Versioning/BPA on; v1/v2 versions retained (124/90 B); app/role-authorized access; presign implemented | **PASS (captured; optional direct-denial/presign capture absent)** | `MC-R5-02/03/05/06/07` |
| **T5 Recovery** | Snapshot and successful restore evidence | Snapshot complete; restored volume attached; mount and DB row shown; complete device-ID chain inconclusive | **PASS with documented linkage limitation; mapping inconclusive** | `MC-R4-02/03/04/05/06` |
| **T6 Security** | ≥1 allowed + 2 blocked network tests; IAM allowed/denied | IAM STS identity and restricted-action simulator captured; external blocked 5432/SSH procedures prepared but untested | **Partial — NOT PASS** | `MC-R2-01..06`, `MC-R3-04/05/06` |
| **T7 Automation** | Reusable CLI/script executes with verifiable results | Help + EC2/EBS/S3 outputs; executable read-only script with validation/error handling | **PASS (captured; not independently re-run)** | `MC-R7-01..04`, script |
| **T8 Operational failure** | Diagnose stopped/unhealthy container and recover | Isolated local DB failure produced 503/unhealthy; logs identified cause; recovery restored health and task | **PASS for isolated local stack; production NOT TESTED** | `MC-R8-10` |

### Appendix B — Team contribution table and owner placeholders

The archived Milestone A proposal lists the six team members and lead areas below. The repository history does not reliably map commits/evidence to individual members (many commit messages are generic refactors/session checkpoints), so the task/date/commit columns are **clearly marked placeholders** and must be completed by the owner from the team's actual contribution log. Do not submit this table with placeholders unfilled.

| Member (from archived proposal — confirm active membership) | Lead area (from proposal) | Actual contribution / task | Date | Commit / evidence |
|---|---|---|---|---|
| Mostafa Abozead | Solution architect / researcher | `[OWNER MUST PROVIDE: task/contribution]` | `[OWNER MUST PROVIDE: date]` | `[OWNER MUST PROVIDE: commit/evidence]` |
| Omar Abdou | AWS compute & networking | `[OWNER MUST PROVIDE: task/contribution]` | `[OWNER MUST PROVIDE: date]` | `[OWNER MUST PROVIDE: commit/evidence]` |
| Farah Ghassan Ahmed | Identity & storage | `[OWNER MUST PROVIDE: task/contribution]` | `[OWNER MUST PROVIDE: date]` | `[OWNER MUST PROVIDE: commit/evidence]` |
| Habiba Hamada Zakaria | Docker & deployment | `[OWNER MUST PROVIDE: task/contribution]` | `[OWNER MUST PROVIDE: date]` | `[OWNER MUST PROVIDE: commit/evidence]` |
| Abdelrahman Hamed | Automation & cost | `[OWNER MUST PROVIDE: task/contribution]` | `[OWNER MUST PROVIDE: date]` | `[OWNER MUST PROVIDE: commit/evidence]` |
| Mohamed Sedeek | Testing & documentation | `[OWNER MUST PROVIDE: task/contribution]` | `[OWNER MUST PROVIDE: date]` | `[OWNER MUST PROVIDE: commit/evidence]` |

**Owner must provide/confirm:** final six-member roster and spelling; each member's concrete contributions, dates, and matching commit/evidence references (per specification section 3); confirmation that all six participated in the live demonstration; and any changes needed if membership differed from the archived proposal.

### Appendix C — AI-assistance declaration

AI assistance was used in this repository during development and documentation (for example code/test drafting and documentation reconciliation). Per the project specification, the team must declare and verify all generative-AI assistance. Because individual team-member AI use is not recorded in repository evidence, the exact declaration below is a **template** and must be completed/confirmed by the owner:

- **Tools/models used:** `[OWNER MUST PROVIDE: exact tools/models used, including any AI coding assistant or chat tool]`
- **Tasks assisted:** `[OWNER MUST PROVIDE: e.g., drafting/refactoring code and tests, evidence-tracking updates, documentation/report preparation]`
- **Human review/verification:** `[OWNER MUST PROVIDE: how each member reviewed, ran, corrected, and accepted AI-assisted output]`
- **Responsibility statement:** `[OWNER MUST PROVIDE: team acknowledgement that all submitted work was verified by the team and that AI-assisted content is declared per course academic-integrity rules]`

### Appendix D — Detailed test records and evidence map

The complete per-test records (goal, input/steps, expected output, actual result, pass/partial outcome, date, and evidence links) are maintained in [`T1-T8-test-records.md`](T1-T8-test-records.md). The [evidence index](../evidence-index.md) maps every existing screenshot, fixture, script, and new documentation artifact to R1–R8 and T1–T8, and explicitly marks missing or unverified items.
