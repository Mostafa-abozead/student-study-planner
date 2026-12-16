# Milestone C evidence index

**Workspace tasks:** C0.1 (workspace creation); C0.2 (requirement coverage); C1.1 (read-only AWS inventory and R1–R4 evidence review); C2.1 (S3 integration reconnaissance, accepted); C2.2 (S3 attachment design decisions); tracking reconciliation (2026-12-16)
**Workspace created:** 2026-12-16
**Status:** Tracking index only. Evidence files exist for R1–R8, but **no item is marked `VERIFIED_AND_RECORDED`**. Nine R6 PNG files and nine R8 PNG files are currently untracked local files. No test is marked PASS. This index records the actual files present in the repository and the gaps that remain; it does not independently verify runtime claims.

This index tracks Milestone C evidence for requirements R1–R8, the T1–T8 test-case requirements, and the three required research decisions. Filenames below are the **actual files currently present**; where a file is absent, the gap is stated rather than a planned filename being shown as existing. Explanatory requirements may be recorded in the report or test records rather than new screenshots. Do not treat this index, the Milestone B package, or archived AWS documents as current-state proof.

## Provenance and status values

Three kinds of information are distinguished throughout:

- **Independently verified repository artifacts:** file presence, Git tracking status, code/configuration contents, script permissions, and file checksum checks performed by read-only inspection. This does not verify runtime behavior.
- **Captured evidence (pending review):** screenshots, logs, measurement files, and docs that exist in the workspace; their existence was checked, but their contents and claims have not been independently accepted or marked verified. Where a capture was not opened during reconciliation, its content description is inferred from its filename and remains unverified.
- **Operator-reported runtime results:** results visible in screenshots or reported from console/EC2-host sessions. These are not independently rerun and are not evidence of a test PASS by themselves.

| Status | Meaning |
|---|---|
| `CAPTURED_PENDING_REVIEW` | An evidence file exists in the workspace (tracked unless labeled untracked), but it has not been reviewed/accepted as verified evidence. |
| `PENDING_REVALIDATION` | Earlier work or artifacts are reported to exist, but current state or raw evidence has not been freshly verified. |
| `PENDING_IMPLEMENTATION` | The required capability, integration, script, or document is missing. |
| `PENDING_CAPTURE` | Implementation or prior work may exist, but the required evidence or documentation has not been captured and recorded. |
| `VERIFIED_AND_RECORDED` | Actual current evidence exists, has been reviewed, and is linked/recorded as accepted. |

**Current verified count:** 0. Nothing is marked `VERIFIED_AND_RECORDED` until reviewed and accepted.

**Public IP note:** captured screenshots show different EC2 public IPv4 addresses for the same instance ID (`3.238.89.157` in R1/R5/R6-02/R6-03/R7 and `3.218.143.114` in R6-04). Public IPv4 addresses can change after an EC2 stop/start; no single address should be treated as permanent in the report.

## Baseline (`evidence/00-baseline/`)

| Path | Git status | What it records | Status / note |
|---|---|---|---|
| `evidence/00-baseline/C1.1-aws-readonly-inventory.md` | tracked | C1.1 read-only inventory attempt blocked by `NoCredentials` (exit 253); classification and safe manual commands | Documentation of a blocker, not current AWS proof |

## R1 — EC2: cloud compute and application delivery

### Captured evidence

| Path | Git status | Recorded content | Status / gaps |
|---|---|---|---|
| `evidence/01-r1-ec2/MC-R1-01-ec2-instance-details.png` | tracked | Console details for instance `i-07cebb64a1b4a26b3` (running, `t3.small`, `us-east-1a`, `LabRole`, 3/3 status checks, VPC/subnet, public/private IP) | `CAPTURED_PENDING_REVIEW` |
| `evidence/01-r1-ec2/MC-R1-02-ec2-status-checks.png` | tracked | EC2 status checks capture | `CAPTURED_PENDING_REVIEW` |
| `evidence/01-r1-ec2/MC-R1-03-public-app-health.png` | tracked | Public application `/health` capture | `CAPTURED_PENDING_REVIEW` |

### Verified repository facts and gaps

- Public workflow capture `MC-R1-04` (user completes a create/update/retrieve workflow on the deployed app) **does not exist**; a deployed task detail page is visible in `MC-R5-05-s3-upload-success.png`, but that is an attachment capture, not an R1 workflow record.
- Server bootstrap/installation steps and AMI/instance-type selection rationale are not yet documented in the final report/test record.
- No independent live AWS revalidation was performed for this index.

## R2 — VPC and network isolation

### Captured evidence

| Path | Git status | Recorded content | Status / gaps |
|---|---|---|---|
| `evidence/02-r2-network/MC-R2-01-vpc-details.png` | tracked | VPC details | `CAPTURED_PENDING_REVIEW` |
| `evidence/02-r2-network/MC-R2-02-subnets.png` | tracked | Public subnet `student-study-planner-public-subnet` (`10.20.1.0/24`, `us-east-1a`, public route table) | `CAPTURED_PENDING_REVIEW` |
| `evidence/02-r2-network/MC-R2-02-subnets2.png` | tracked | Private subnet `student-study-planner-private-subnet` (`10.20.2.0/24`, `us-east-1a`, private route table) | `CAPTURED_PENDING_REVIEW` |
| `evidence/02-r2-network/MC-R2-03-route-tables.png` | tracked | Public route table routes (`0.0.0.0/0` → Internet Gateway and local) | `CAPTURED_PENDING_REVIEW` |
| `evidence/02-r2-network/MC-R2-03-route-tables2.png` | tracked | Private route table routes (local route only) | `CAPTURED_PENDING_REVIEW` |
| `evidence/02-r2-network/MC-R2-04-security-group.png` | tracked | Security group inbound rules (SSH and HTTP; no port 5432 rule) | `CAPTURED_PENDING_REVIEW` |

### Gaps

- **Blocked-path and allowed-path test records are absent:** no allowed-HTTP test, blocked-database test, or blocked-SSH test file exists. Configuration screenshots do not replace these tests.
- Test records must include command/steps, expected result, actual result, date, and outcome.

## R3 — IAM and access control

### Captured evidence

| Path | Git status | Recorded content | Status / gaps |
|---|---|---|---|
| `evidence/03-r3-iam/MC-R3-01-instance-role.png` | tracked | Instance/role capture | `CAPTURED_PENDING_REVIEW`; **byte-identical to `MC-R3-02`** (same SHA-256) |
| `evidence/03-r3-iam/MC-R3-02-role-permissions.png` | tracked | Filename implies role permissions | `CAPTURED_PENDING_REVIEW`; **duplicate of `MC-R3-01`**, not distinct permissions evidence |
| `evidence/03-r3-iam/MC-R3-03-policy-details.png` | tracked | Filename implies policy details | `CAPTURED_PENDING_REVIEW`; image shows the global IAM Policies list, not a role policy or permission detail |

### Gaps

- No `sts get-caller-identity` identity record.
- No demonstrated allowed action or denied action under least-privilege/restriction testing.
- No permission matrix document.
- R3 evidence must not be presented as complete; the duplicate and mislabeled captures need replacement or explicit clarification.

## R4 — EBS: persistent block storage and recovery

### Captured evidence

| Path | Git status | Recorded content | Status / gaps |
|---|---|---|---|
| `evidence/04-r4-ebs/MC-R4-01-original-volume.png` | tracked | Original data volume capture | `CAPTURED_PENDING_REVIEW` |
| `evidence/04-r4-ebs/MC-R4-02-snapshot-completed.png` | tracked | Snapshot completed capture | `CAPTURED_PENDING_REVIEW` |
| `evidence/04-r4-ebs/MC-R4-03-restored-volume.png` | tracked | Restored volume capture | `CAPTURED_PENDING_REVIEW` |
| `evidence/04-r4-ebs/MC-R4-04-restore-mount.png` | tracked | Restore mount capture | `CAPTURED_PENDING_REVIEW` |
| `evidence/04-r4-ebs/MC-R4-05-database-restore.png` | tracked | Restore-test database check (`tasks` row `EBS-PERSISTENCE-TEST`) | `CAPTURED_PENDING_REVIEW` |

### Gaps

- No EC2 stop/start persistence evidence.
- No container-recreation persistence capture in this folder; the only related capture is `evidence/06-r6-docker/MC-R6-07-db-recreation-persistence.png` and should be cross-referenced rather than duplicated.
- Storage-layer explanation (container writable layer vs Docker volume vs EBS-backed bind mount) is still pending in the report/test record.

## R5 — S3: object storage, versioning, and protected sharing

### Verified implementation (repository artifacts, not evidence)

The S3 attachment feature is implemented in the current repository:

- `app/storage.py`: boto3 client using the default credential provider chain; upload (`PutObject`), read (`GetObject`), replacement restore, and presigned GET URL generation; no S3 delete calls.
- `app/models.py`: one-to-one `TaskAttachment` metadata in PostgreSQL (`object_key`, `original_filename`, `content_type`, `size_bytes`, timestamps).
- `app/routes.py`: `POST /tasks/<int:task_id>/attachments` and `GET /tasks/<int:task_id>/attachment`.
- Validation: fixed extension/MIME allowlist, default 5 MB configurable limit, sanitized filenames.
- Optional configuration: `S3_BUCKET_NAME`, `AWS_REGION`, `S3_PRESIGN_EXPIRES_SECONDS` (default 300, maximum 604800), `S3_MAX_UPLOAD_BYTES`; app runs without S3 configured.
- `requirements.txt` includes `boto3==1.45.1`; `.env.example` and `compose.yaml` include S3 settings.
- `tests/test_attachments.py` exists (32 unit tests with a fake S3 client). These tests were not run for this index update; unit tests using SQLite/fakes are not PostgreSQL/S3 integration evidence.

### Captured evidence — actual filenames and sequence

| Path | Git status | Recorded content | Status / gaps |
|---|---|---|---|
| `evidence/05-r5-s3/C2.2-s3-attachment-design.md` | tracked | Approved S3 attachment design decisions and prerequisites | Design documentation only |
| `evidence/05-r5-s3/MC-R5-01-s3-bucket-created.png` | tracked | S3 bucket creation/configuration capture | `CAPTURED_PENDING_REVIEW` |
| `evidence/05-r5-s3/MC-R5-02-s3-versioning-enabled.png` | tracked | Bucket versioning enabled capture | `CAPTURED_PENDING_REVIEW` |
| `evidence/05-r5-s3/MC-R5-03-s3-block-public-access.png` | tracked | Block Public Access configuration capture | `CAPTURED_PENDING_REVIEW` |
| `evidence/05-r5-s3/MC-R5-05-s3-upload-success.png` | tracked | Deployed task page showing attachment metadata (upload) | `CAPTURED_PENDING_REVIEW`; operator-reported runtime result |
| `evidence/05-r5-s3/MC-R5-06-s3-download-success.png` | tracked | Attachment download capture | `CAPTURED_PENDING_REVIEW`; operator-reported runtime result |
| `evidence/05-r5-s3/MC-R5-07-s3-version-history.png` | tracked | S3 version listing output showing two versions for `tasks/1/attachment` and "previous S3 version is preserved" | `CAPTURED_PENDING_REVIEW`; operator-reported runtime result, not a test PASS or accepted T4 result |
| `evidence/05-r5-s3/s3-test-v1.txt` | tracked | Upload fixture text (`CSE363 S3 Attachment Test`, Version: 1) | **Test input fixture**, not a result |
| `evidence/05-r5-s3/s3-test-v2.txt` | tracked | Upload fixture text (`CSE363 S3 Attachment Test`, Version: 2) | **Test input fixture**, not a result |

Sequence correction: actual sequence is `MC-R5-01` bucket created, `MC-R5-02` versioning enabled, `MC-R5-03` Block Public Access, **no `MC-R5-04` file**, `MC-R5-05` upload, `MC-R5-06` download, `MC-R5-07` version history. Earlier planned filenames (for example private-bucket-settings/object-upload/restricted-download) do not exist and must not be cited.

### Gaps

- No dedicated **restricted/direct-access denial** evidence (for example, unauthenticated direct object access failing while Block Public Access is enabled).
- No explicit presigned-URL capture or record (the download redirect/presigned mechanism is implemented and `MC-R5-06` is a download capture, but the controlled-access proof still needs a clear record).
- Test record and report integration pending; the implementation's lack of application authentication is a documented limitation.

## R6 — Docker: complete multi-container solution

### Verified implementation (repository artifacts, not evidence)

- `Dockerfile`: `python:3.12-slim` base, requirements-first dependency installation layer, non-root `app` user, Gunicorn 2 workers on port 8000.
- `compose.yaml`: `web` + `db` services, health checks, `restart: unless-stopped`, PostgreSQL port 5432 unpublished, `postgres_data` named volume.
- `compose.ec2.yaml`: EC2 override with EBS bind mount (`EBS_DATA_DIR`) and host port 80 (`!override`).

### Captured evidence — actual filenames

| Path | Git status | Recorded content | Status / gaps |
|---|---|---|---|
| `evidence/06-r6-docker/MC-R6-01-docker-build-measurement.txt` | **tracked** (commit `d0166ee`) | Saved Docker build measurement: first timed `docker compose build web` 303.49 s, unchanged rebuild 1.99 s; BuildKit log lines; image metadata; explicit limitations (not a cold-cache build, no `--no-cache` baseline) | `CAPTURED_PENDING_REVIEW`; recorded measured commit `9850601`, current HEAD is now `d0166ee` |
| `evidence/06-r6-docker/MC-R6-02-compose-health.png` | **untracked local file** | Compose service status/health and local `/health` output | `CAPTURED_PENDING_REVIEW`; untracked |
| `evidence/06-r6-docker/MC-R6-03-non-root-user.png` | **untracked local file** | `docker compose exec web id` output (`uid=999(app) gid=999(app)`) | `CAPTURED_PENDING_REVIEW`; untracked |
| `evidence/06-r6-docker/MC-R6-04-ebs-bind-mount.png` | **untracked local file** | Container mount `/mnt/study-data/postgres` → `/var/lib/postgresql/data`; `findmnt` shows `/dev/nvme1n1` | `CAPTURED_PENDING_REVIEW`; untracked; screenshot shows public IP `3.218.143.114` |
| `evidence/06-r6-docker/MC-R6-05-compose-network.png` | **untracked local file** | Compose network capture | `CAPTURED_PENDING_REVIEW`; untracked |
| `evidence/06-r6-docker/MC-R6-06-service-logs.png` | **untracked local file** | Service logs capture | `CAPTURED_PENDING_REVIEW`; untracked |
| `evidence/06-r6-docker/MC-R6-07-db-recreation-persistence.png` | **untracked local file** | Database recreation persistence capture | `CAPTURED_PENDING_REVIEW`; untracked |
| `evidence/06-r6-docker/MC-R6-08-failure-detection.png` | **untracked local file** | Failure detection capture | `CAPTURED_PENDING_REVIEW`; untracked |
| `evidence/06-r6-docker/MC-R6-09-service-recovery.png` | **untracked local file** | Service recovery capture | `CAPTURED_PENDING_REVIEW`; untracked |
| `evidence/06-r6-docker/MC-R6-10-health-after-recovery.png` | **untracked local file** | Health after recovery capture | `CAPTURED_PENDING_REVIEW`; untracked |

### Gaps

- **Nine PNGs are currently untracked local files** (`MC-R6-02` through `MC-R6-10`); they must be reviewed and committed/packaged or otherwise handled before final submission.
- No clean-deployment evidence from the documented repository (fresh build/start from a clean state).
- No image-size comparison capture exists.
- R6 explanation of the two tracked improvements (non-root execution; dependency-layer caching) and test record pending. `MC-R6-01` is a captured measurement, not an accepted result; its own limitations section states the first build was not a cold-cache controlled benchmark.

## R7 — AWS CLI and repeatable operations

### Verified implementation (repository artifact, not evidence)

`scripts/aws/inspect-resources.sh` is tracked and executable, uses the default credential chain, performs read-only EC2 instance, EBS volume/snapshot, and S3 versioning/Block Public Access operations, and includes help text, argument validation, and error handling.

### Captured evidence

| Path | Git status | Recorded content | Status / gaps |
|---|---|---|---|
| `evidence/07-r7-aws-cli/MC-R7-01-aws-cli-help.png` | tracked | Script help output capture | `CAPTURED_PENDING_REVIEW` |
| `evidence/07-r7-aws-cli/MC-R7-02-ec2-inventory.png` | tracked | Script output showing EC2 and EBS inventory (operator session on EC2 host) | `CAPTURED_PENDING_REVIEW`; operator-reported runtime result |
| `evidence/07-r7-aws-cli/MC-R7-03-ebs-inventory.png` | tracked | Script EBS inventory capture | `CAPTURED_PENDING_REVIEW` |
| `evidence/07-r7-aws-cli/MC-R7-04-s3-configuration.png` | tracked | Script S3 configuration capture | `CAPTURED_PENDING_REVIEW` |

### Gaps

- CLI-versus-Management-Console advantage/limitation explanation is pending in the report.
- Test record (T7) pending.

## R8 — Operations, reliability, and cost awareness

### Captured evidence — actual filenames

All nine PNGs below are **untracked local files** added to `evidence/08-r8-operations/` on 2026-12-16; none is committed. Content descriptions for files not opened during reconciliation are inferred from filenames and remain pending review.

| Path | Git status | Recorded content | Status / gaps |
|---|---|---|---|
| `evidence/08-r8-operations/MC-R8-01-ec2-status-checks.png` | **untracked local file** | Inspected: `aws ec2 describe-instance-status` output for instance `i-07cebb64a1b4a26b3` (state `running`, status `ok`); console shows public IP `3.218.143.114` | `CAPTURED_PENDING_REVIEW`; untracked; operator-reported runtime result |
| `evidence/08-r8-operations/MC-R8-02-cloudwatch-cpu-metrics.png` | **untracked local file** | CloudWatch CPU metrics capture (per filename) | `CAPTURED_PENDING_REVIEW`; untracked |
| `evidence/08-r8-operations/MC-R8-03-docker-runtime-metrics.png` | **untracked local file** | Docker runtime metrics capture (per filename) | `CAPTURED_PENDING_REVIEW`; untracked |
| `evidence/08-r8-operations/MC-R8-04-compose-health-status.png` | **untracked local file** | Compose health/status capture (per filename) | `CAPTURED_PENDING_REVIEW`; untracked |
| `evidence/08-r8-operations/MC-R8-05-ebs-cost-inventory.png` | **untracked local file** | EBS cost-related inventory capture (per filename) | `CAPTURED_PENDING_REVIEW`; untracked; not a cost estimate table |
| `evidence/08-r8-operations/MC-R8-06-ebs-snapshot-inventory.png` | **untracked local file** | EBS snapshot inventory capture (per filename) | `CAPTURED_PENDING_REVIEW`; untracked |
| `evidence/08-r8-operations/MC-R8-07-s3-versioning-status.png` | **untracked local file** | S3 versioning status capture (per filename) | `CAPTURED_PENDING_REVIEW`; untracked |
| `evidence/08-r8-operations/MC-R8-08-s3-block-public-access.png` | **untracked local file** | S3 Block Public Access capture (per filename) | `CAPTURED_PENDING_REVIEW`; untracked |
| `evidence/08-r8-operations/MC-R8-09-s3-storage-inventory.png` | **untracked local file** | S3 storage inventory capture (per filename) | `CAPTURED_PENDING_REVIEW`; untracked |

### Gaps

- No cost-estimate table file (no `MC-R8-05-cost-estimate.md`): no estimated-cost analysis with region, assumptions, or hidden-charge notes exists yet.
- No tested cleanup-checklist file (no `MC-R8-06-cleanup-checklist.md`).
- No R8 failure diagnosis/recovery record with pass/fail outcome (actual `MC-R8-03`/`MC-R8-04` filenames are runtime metrics and compose health captures; `MC-R6-08/09/10` remain the failure/recovery captures under R6).
- No consolidated R8 test/operations record; all nine R8 PNGs are untracked and pending review.

## Research, report, and final deliverables

- `evidence/09-research/` — only `.gitkeep`; no research evidence files.
- `research/` — only `.gitkeep`; three decision documents and measurement summary pending.
- `report/` — only `.gitkeep`; final report pending.
- `final/` — only `.gitkeep`; final package/diagram/ZIP pending.

## T1–T8 test-case status

No test is marked PASS. Screenshot presence is not a test outcome. Each test record still needs the goal, input/steps, expected output, actual result, pass/fail outcome, date, and evidence reference.

| Test | Current status | Existing captures | Missing |
|---|---|---|---|
| T1 — Reachability | `CAPTURED_PENDING_REVIEW` | `MC-R1-03` public health; `MC-R5-05` deployed task page | Public task workflow capture (`MC-R1-04`) and test record |
| T2 — Container cooperation | `CAPTURED_PENDING_REVIEW` | `MC-R6-02`, `MC-R6-05`, `MC-R6-06` (two services, health/status, network, logs) | Test record with expected/actual/outcome |
| T3 — Persistence | `CAPTURED_PENDING_REVIEW` | `MC-R6-07` DB recreation persistence | EC2 stop/start persistence (`MC-R4`), test record |
| T4 — Storage protection | `CAPTURED_PENDING_REVIEW` | `MC-R5-01/02/03/05/06/07` | Restricted/direct-access denial evidence, presigned-URL record, test record |
| T5 — Recovery | `CAPTURED_PENDING_REVIEW` | `MC-R4-01..05`, `MC-R6-08/09/10` | Consolidated recovery test record |
| T6 — Security | `CAPTURED_PENDING_REVIEW` | `MC-R2-01..04`, `MC-R3-01..03` (R3 weak/duplicate) | Blocked-path network tests, IAM allowed/denied, permission matrix, test record |
| T7 — Automation | `CAPTURED_PENDING_REVIEW` | `scripts/aws/inspect-resources.sh`, `MC-R7-01..04` | Test record, CLI-vs-Console explanation |
| T8 — Operational failure | `CAPTURED_PENDING_REVIEW` | `MC-R6-08/09/10` | Diagnosis/recovery record with pass/fail, date, evidence references |

## Remaining gaps summary

1. R2 allowed/blocked path tests are missing.
2. R3 IAM evidence is incomplete: duplicate `MC-R3-01`/`MC-R3-02`, mislabeled `MC-R3-03`, missing STS identity, allowed/denied action, and permission matrix.
3. R5 restricted-access denial proof and explicit presigned-URL record are missing; test fixtures are not results.
4. R8 cost estimate, tested cleanup checklist, failure diagnosis/recovery record, and consolidated operations record are missing; nine R8 PNG captures are untracked local files.
5. R6 clean-deployment evidence is missing; nine R6 PNGs are untracked local files.
6. R1 public workflow capture and R1 bootstrap/AMI rationale are missing.
7. R4 EC2 stop/start persistence capture is missing.
8. No T1–T8 test-record file exists; no research decision docs, final report, as-built Milestone C architecture diagram, references, contribution log, or AI declaration exist yet.

## Previously performed work versus fresh evidence

Archived AWS descriptions, audits, runbooks, screenshots, and Milestone B evidence are historical or point-in-time records, not live Milestone C verification. Previously reported persistence/stop-start/snapshot/restore and network tests from earlier sessions are not current proof unless represented by the actual files listed above and reviewed.

## Revision history

- C0.1–C0.2: workspace and initial requirement tracking created.
- C1.1: local read-only AWS inventory blocked by `NoCredentials`; blocker record saved.
- C2.1–C2.2: S3 attachment integration reconnaissance and design documented.
- Later work: S3 attachments implemented with tests; R1–R7 evidence screenshots captured; `scripts/aws/inspect-resources.sh` added; `MC-R6-01-docker-build-measurement.txt` added.
- 2026-12-16 tracking reconciliation: replaced stale planned filenames with actual files, recorded Git tracking status (including nine untracked R6 PNGs and nine untracked R8 PNGs), corrected R5 sequence, preserved gaps, and separated verified repository artifacts, captured evidence, and operator-reported runtime results.
