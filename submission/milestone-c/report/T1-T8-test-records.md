# Milestone C — T1–T8 test records

**Date:** Captures dated 2026-12-16 from repository/workspace record (timestamps are not embedded in every screenshot); documentation review 2026-12-17.
**Evidence basis:** operator-captured screenshots and command outputs in `submission/milestone-c/evidence/`, visually reviewed and cross-checked with repository code/configuration. A fresh isolated local Compose deployment and failure/recovery test were also executed for this closure pass; they are not live AWS evidence. The latest local pytest command reported `92 passed`; fixtures use SQLite/fake S3, not PostgreSQL/S3 integration.
**Status legend:** `PASS` = actual captured output shows the expected result (not independently re-run); `PARTIAL` = some expected evidence exists but a required condition is missing; `NOT PASS / MISSING` = required test output is absent.

## T1 — Reachability

- **Goal:** A user reaches the deployed EC2 application and completes a meaningful workflow.
- **Input/steps:** Open the deployed public endpoint `/health`; open the deployed task detail page; observe attachment upload/download workflow.
- **Expected output:** Public endpoint responds successfully; user completes a meaningful application workflow on the EC2 deployment.
- **Actual result:** `MC-R1-03` shows public `/health` returning `{"database":"connected","status":"ok"}`. `MC-R5-05` and `MC-R5-06` show public task detail pages with attachment upload/replacement and browser download. No complete create/update/list task workflow sequence on the deployed endpoint is captured; the Milestone B create/update/list workflow was local. Some attachment captures do not by themselves display the public URL/instance context. `MC-R1-05-public-task-workflow.txt` now contains the repository-derived owner procedure, but it has not been run because the current public endpoint is unavailable in this workspace.
- **Outcome:** **PARTIAL — not PASS; owner execution NOT TESTED.** Reachability and attachment workflow are shown; the full meaningful task workflow on the deployed EC2 endpoint is not directly evidenced.
- **Date:** 2026-12-16 capture; 2026-12-17 review.
- **Evidence:** [MC-R1-03](../evidence/01-r1-ec2/MC-R1-03-public-app-health.png), [MC-R1-01](../evidence/01-r1-ec2/MC-R1-01-ec2-instance-details.png), [MC-R5-05](../evidence/05-r5-s3/MC-R5-05-s3-upload-success.png), [MC-R5-06](../evidence/05-r5-s3/MC-R5-06-s3-download-success.png), [MC-R1-05 procedure/result record](../evidence/01-r1-ec2/MC-R1-05-public-task-workflow.txt).

## T2 — Container cooperation

- **Goal:** Two Compose services communicate; status, logs, and a health check are shown.
- **Input/steps:** Inspect `docker compose ps` output, port mappings, Compose network membership, container logs, and `/health`.
- **Expected output:** `web` and `db` running/healthy; PostgreSQL port 5432 unpublished; web published on host port 80 to port 8000; both containers on the same Compose network; logs show application/DB activity; `/health` returns HTTP 200 with database connected.
- **Actual result:** `MC-R6-02` shows both services healthy, `db` exposing only internal 5432 (not published), `web` `0.0.0.0:80->8000`, and `/health` HTTP 200 with database connected. `MC-R6-05` shows both containers attached to `student-study-planner_default`. `MC-R6-06` shows web access/health logs and PostgreSQL checkpoint logs. `MC-R6-03` shows the `web` container runs as `uid=999(app)`. `MC-R8-04` repeats healthy Compose status.
- **Outcome:** **PASS** (based on captured actual output; not independently re-run).
- **Date:** 2026-12-16 capture; 2026-12-17 review.
- **Evidence:** [MC-R6-02](../evidence/06-r6-docker/MC-R6-02-compose-health.png), [MC-R6-03](../evidence/06-r6-docker/MC-R6-03-non-root-user.png), [MC-R6-05](../evidence/06-r6-docker/MC-R6-05-compose-network.png), [MC-R6-06](../evidence/06-r6-docker/MC-R6-06-service-logs.png), [MC-R8-04](../evidence/08-r8-operations/MC-R8-04-compose-health-status.png).

## T3 — Persistence

- **Goal:** A saved record/file remains available after a container is recreated.
- **Input/steps:** Confirm saved database row `EBS-PERSISTENCE-TEST`; force-recreate the `db` service with `docker compose up -d --force-recreate db`; query the data again. Also observe the bind mount.
- **Expected output:** The saved row remains present after `db` container recreation; database files live on the EBS-backed host mount rather than only in the container writable layer.
- **Actual result:** `MC-R6-07` shows `EBS-PERSISTENCE-TEST` still present after `up -d --force-recreate db`. `MC-R6-04` shows bind mount `/mnt/study-data/postgres` → `/var/lib/postgresql/data` and `findmnt` showing `/dev/nvme1n1` XFS mounted at `/mnt/study-data`.
- **Outcome:** **PASS for container recreation** (captured output; not independently re-run). EC2 stop/start persistence is a separate R4 gap and was not tested.
- **Date:** 2026-12-16 capture; 2026-12-17 review.
- **Evidence:** [MC-R6-07](../evidence/06-r6-docker/MC-R6-07-db-recreation-persistence.png), [MC-R6-04](../evidence/06-r6-docker/MC-R6-04-ebs-bind-mount.png), [MC-R4-01](../evidence/04-r4-ebs/MC-R4-01-original-volume.png).

## T4 — Storage protection

- **Goal:** S3 version history and a controlled object-access method are demonstrated.
- **Input/steps:** Verify bucket versioning and Block Public Access; upload fixture `s3-test-v1.txt` (90 B); replace with `s3-test-v2.txt` (124 B); download via application; list object versions using role-authorized boto3.
- **Expected output:** Versioning enabled; Block Public Access enabled; previous version preserved under the same key after replacement; access through the application/role (private bucket) works.
- **Actual result:** `MC-R5-02` shows versioning `Enabled`; `MC-R5-03` shows Block Public Access `On` with all four settings enabled and no bucket policy. `MC-R5-05`/`MC-R5-06` show attachment metadata/download for v1 (90 B) and v2 (124 B). `MC-R5-07` shows two versions for `tasks/1/attachment` with sizes 124 and 90 and `PASS: Previous S3 version is preserved`. Fixtures are exactly 90 and 124 bytes. Role-authorized application access is evidenced by upload/download and boto3 listing; presigned redirect is implemented in `app/storage.py`/`app/routes.py`.
- **Outcome:** **PASS for required T4 demonstration** (captured output; not independently re-run). Optional strengthening not captured: unauthenticated direct-object URL denial and an explicit presigned-URL/expiry capture.
- **Date:** 2026-12-16 capture; 2026-12-17 review.
- **Evidence:** [MC-R5-02](../evidence/05-r5-s3/MC-R5-02-s3-versioning-enabled.png), [MC-R5-03](../evidence/05-r5-s3/MC-R5-03-s3-block-public-access.png), [MC-R5-05](../evidence/05-r5-s3/MC-R5-05-s3-upload-success.png), [MC-R5-06](../evidence/05-r5-s3/MC-R5-06-s3-download-success.png), [MC-R5-07](../evidence/05-r5-s3/MC-R5-07-s3-version-history.png), fixtures [v1](../evidence/05-r5-s3/s3-test-v1.txt) and [v2](../evidence/05-r5-s3/s3-test-v2.txt).

## T5 — Recovery (snapshot/restore)

- **Goal:** Demonstrate EBS snapshot and successful restore evidence (or approved substitute when restricted).
- **Input/steps:** Create snapshot of the 20 GiB data volume; restore snapshot to a new 20 GiB volume; attach/mount and start a restore-test database; query a sample record.
- **Expected output:** Snapshot completes; restored volume exists/attaches; sample record is readable from restored storage.
- **Actual result:** `MC-R4-02` shows `snap-055ff8d0859a2e24e` completed 100% (20 GiB, source `vol-026424a47d8678b69`). `MC-R4-03` shows restored volume `vol-09af7c0a174d357f0` attached. `MC-R4-04` shows a 20 GiB XFS device mounted at `/mnt/study-data` and another 20 GiB device unmounted, but the image does not explicitly link the mounted device path to `vol-09af7c0a174d357f0`. `MC-R4-05` shows the `restore-test-db` container contains `tasks` and the row `EBS-PERSISTENCE-TEST`.
- **Outcome:** **PASS with documented linkage limitation** (combined captured evidence; not independently re-run). The restore is supported by snapshot status, restored volume, mount, and restored DB row; a single explicit volume-ID-to-device mapping transcript is missing.
- **Date:** 2026-12-16 capture; 2026-12-17 review.
- **Evidence:** [MC-R4-01](../evidence/04-r4-ebs/MC-R4-01-original-volume.png), [MC-R4-02](../evidence/04-r4-ebs/MC-R4-02-snapshot-completed.png), [MC-R4-03](../evidence/04-r4-ebs/MC-R4-03-restored-volume.png), [MC-R4-04](../evidence/04-r4-ebs/MC-R4-04-restore-mount.png), [MC-R4-05](../evidence/04-r4-ebs/MC-R4-05-database-restore.png).

## T6 — Security

- **Goal:** Network boundary tests (at least one allowed and two blocked paths per R2) and IAM permission/denial evidence where allowed.
- **Input/steps:** Capture VPC/subnet/route/SG configuration; demonstrate allowed public HTTP and internal app→db path; attempt external connection to database port 5432 and SSH from outside the authorized source; capture IAM allowed action(s) and denied action where permitted.
- **Expected output:** Allowed path works; both blocked attempts fail with recorded command, expected, and actual result; IAM permissions/denial documented.
- **Actual result:** `MC-R2-01`–`MC-R2-04` show VPC/subnet/routes and SG configuration with HTTP 80, restricted SSH sources, and no 5432 rule. Allowed paths are shown by public `/health` (`MC-R1-03`) and Compose health (`MC-R6-02`). **No blocked-port or blocked-SSH test output exists.** `MC-R2-05` and `MC-R2-06` document the exact external probes but are NOT TESTED because the current endpoint and verified external source are unavailable. IAM allowed application S3 access is indicated (`MC-R5-07`, `MC-R5-05/06`). `MC-R3-04` captures STS caller identity and `MC-R3-05` captures a policy simulation `ImplicitDeny` for the restricted `iam:CreateUser`; this is not an actual denied API request. The specification's restricted-operation fallback makes the simulation a reasonable equivalent, subject to instructor acceptance. Exact policy statements/trust details remain unavailable; `MC-R3-02` duplicates `MC-R3-01` and `MC-R3-03` is a global policy list.
- **Outcome:** **PARTIAL — NOT PASS.** IAM identity and the restricted-action simulation are captured; two required external blocked-path tests remain NOT TESTED.
- **Date:** 2026-12-16 captures; 2026-12-17 review.
- **Evidence:** [MC-R2-01](../evidence/02-r2-network/MC-R2-01-vpc-details.png), [MC-R2-02 public](../evidence/02-r2-network/MC-R2-02-subnets.png), [MC-R2-02 private](../evidence/02-r2-network/MC-R2-02-subnets2.png), [MC-R2-03 public](../evidence/02-r2-network/MC-R2-03-route-tables.png), [MC-R2-03 private](../evidence/02-r2-network/MC-R2-03-route-tables2.png), [MC-R2-04](../evidence/02-r2-network/MC-R2-04-security-group.png), [MC-R3-01](../evidence/03-r3-iam/MC-R3-01-instance-role.png), [MC-R3-06](../evidence/03-r3-iam/MC-R3-06-permission-matrix.md).

## T7 — Automation

- **Goal:** AWS CLI commands and reusable script execute or produce verifiable results.
- **Input/steps:** Run `scripts/aws/inspect-resources.sh --help`; run the inventory script against the configured bucket and `us-east-1` region; inspect script for comments, inputs, expected results, and safe error handling.
- **Expected output:** Help/inputs/exit codes shown; script performs at least three meaningful read-only operations across at least two AWS services and returns actual inventory output; no embedded credentials.
- **Actual result:** `MC-R7-01` shows help text with options, examples, and exit codes. `MC-R7-02`, `MC-R7-03`, `MC-R7-04` show output for EC2 instance inventory, EBS volumes/snapshots, and S3 versioning/Block Public Access. Repository inspection confirms the script is tracked executable (`100755`), uses the default AWS credential chain, performs five read-only AWS CLI operations across EC2 and S3, validates region/bucket arguments, and handles AWS CLI and configuration errors. No static credentials are present.
- **Outcome:** **PASS** (captured output plus script inspection; not independently re-run). CLI-versus-Console advantage/limitation is documented in the final report.
- **Date:** 2026-12-16 capture; 2026-12-17 review.
- **Evidence:** [MC-R7-01](../evidence/07-r7-aws-cli/MC-R7-01-aws-cli-help.png), [MC-R7-02](../evidence/07-r7-aws-cli/MC-R7-02-ec2-inventory.png), [MC-R7-03](../evidence/07-r7-aws-cli/MC-R7-03-ebs-inventory.png), [MC-R7-04](../evidence/07-r7-aws-cli/MC-R7-04-s3-configuration.png), [script](../../../scripts/aws/inspect-resources.sh).

## T8 — Operational failure

- **Goal:** Team diagnoses a stopped/unhealthy container and brings the system back.
- **Input/steps:** Stop a container, inspect status/logs to diagnose, recover the service, verify health.
- **Expected output:** Realistic failure is observed, diagnosis identifies cause/state, service is restored, and `/health` returns healthy.
- **Actual result:** Earlier `MC-R6-08`–`MC-R6-10` captures show manual web stop/restart but are overlapping and do not diagnose a fault. In the isolated local stack, stopping only its database produced `/health` HTTP 503 and web `unhealthy`; retained logs identified `Database health check failed` and a SQLAlchemy/psycopg `OperationalError` from temporary name-resolution failure to the deliberately stopped Compose database. Restarting that isolated database returned both services to healthy, `/health` to HTTP 200/database connected, and the same updated task remained retrievable. An initial bounded log grep missed the message; direct follow-up log inspection confirmed it. The exact record is [MC-R8-10](../evidence/08-r8-operations/MC-R8-10-diagnosed-failure-recovery.txt).
- **Outcome:** **PASS for isolated local failure diagnosis/recovery; production is NOT TESTED.** The app health check, useful diagnosis logs, recovery, and preserved task were observed in the isolated stack.
- **Date:** 2026-12-16 capture; 2026-12-17 review.
- **Evidence:** [MC-R6-08](../evidence/06-r6-docker/MC-R6-08-failure-detection.png), [MC-R6-09](../evidence/06-r6-docker/MC-R6-09-service-recovery.png), [MC-R6-10](../evidence/06-r6-docker/MC-R6-10-health-after-recovery.png), operational captures in [evidence/08-r8-operations](../evidence/08-r8-operations/).

## What the owner must still capture

- T1: run [MC-R1-05](../evidence/01-r1-ec2/MC-R1-05-public-task-workflow.txt) from an external client after supplying the current public origin.
- T6: external blocked connection to TCP 5432 and blocked SSH from a verified unauthorized source. IAM has a captured STS identity and simulator equivalent for restricted `CreateUser`; exact policy/trust details remain conditional on lab access/instructor requirements.
- T8: isolated local failure/recovery is recorded as PASS in [MC-R8-10](../evidence/08-r8-operations/MC-R8-10-diagnosed-failure-recovery.txt); no production failure was induced.
- R1/R4/R6 extensions: AMI ID; EC2 stop/start persistence (owner approval required); explicit restored-volume-to-device mapping. The isolated clean Compose deployment is captured separately in [MC-R6-11](../evidence/06-r6-docker/MC-R6-11-clean-deployment.txt).
