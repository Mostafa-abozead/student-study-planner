# Milestone C evidence index

**Status date:** 2026-12-17 (evidence captures dated 2026-12-16 where recorded)

**Workspace:** `submission/milestone-c/`

**Git context:** Existing evidence images are unchanged. The 18 R6/R8 PNGs previously flagged as untracked are confirmed tracked at HEAD `4238bee` and were reviewed by the supplied QA review. New documentation artifacts created in this final-documentation pass are in the working tree and have not been committed, staged, or pushed.

## Status categories used in this index

- **Implemented** — code, configuration, or script exists in the repository and was inspected.
- **Captured** — a screenshot, log, or measured artifact exists under `submission/milestone-c/evidence/`.
- **Reviewed** — the content was visually opened and inspected (R6/R8 by the supplied QA review; others in prior/this review). Reviewed is not the same as independently re-executed.
- **Verified by captured output** — the captured command/UI output directly shows the expected actual result for the stated check. It was **not independently re-run** during documentation.
- **Missing / not independently re-run** — required evidence or a fresh live AWS check does not exist, or a live check was not executed.

**Important:** Screenshot presence alone is not a test PASS. No independent live AWS revalidation was performed for this package (local AWS credentials unavailable; C1.1 failed with `NoCredentials`). Public IPv4 addresses captured (`3.238.89.157`, `3.218.143.114`) are dynamic and not permanent.

## Final documentation artifacts

| Artifact | Path | State / note |
|---|---|---|
| Final technical report | [`report/Milestone-C-Report.md`](report/Milestone-C-Report.md) / [`report/Milestone-C-Report.pdf`](report/Milestone-C-Report.pdf) | Created; covers problem, architecture, implementation, 3 decisions, R1–R8/T1–T8 status, recovery, security, cost, cleanup, contribution/AI placeholders, references. Rendered PDF is 13 pages total: main body pages 2–10 (9 pages), references pages 11–12, appendices pages 12–13. |
| T1–T8 test records | [`report/T1-T8-test-records.md`](report/T1-T8-test-records.md) | Created; full goal/steps/expected/actual/outcome/date/evidence records; honest PASS/partial gaps |
| As-built architecture diagram | [`final/Milestone-C-Architecture.png`](final/Milestone-C-Architecture.png) | Created from [DOT source](final/Milestone-C-Architecture.dot); distinguishes deployed vs conceptual/not-deployed resources |
| Final submission checklist | [`final/SUBMISSION-CHECKLIST.md`](final/SUBMISSION-CHECKLIST.md) | Created; links report/diagram/evidence/scripts/references and lists owner-required items and missing captures |
| Research decision 1 | [`research/decision-01-compute-choice.md`](research/decision-01-compute-choice.md) | Created; alternatives, criteria, sources, labeled evidence, choice, limitations |
| Research decision 2 | [`research/decision-02-storage-choice.md`](research/decision-02-storage-choice.md) | Created; same required decision-record fields |
| Research decision 3 | [`research/decision-03-build-design.md`](research/decision-03-build-design.md) | Created; covers build caching/non-root vs alternatives; cites measured limitations |
| Measurement summary | [`research/measurement-summary.md`](research/measurement-summary.md) | Created from `MC-R6-01`; explicitly not a cold-cache benchmark |
| IAM permission matrix | [`evidence/03-r3-iam/MC-R3-06-permission-matrix.md`](evidence/03-r3-iam/MC-R3-06-permission-matrix.md) | Updated with STS identity and restricted-action simulator captures; simulator is not an actual denied API response; policy statements/trust remain unavailable |
| Cost estimate | [`evidence/08-r8-operations/MC-R8-11-cost-estimate.md`](evidence/08-r8-operations/MC-R8-11-cost-estimate.md) | Updated from public AWS pricing pages; S3 planning rate and configuration-specific Pricing Calculator estimate remain open |
| Cleanup checklist | [`evidence/08-r8-operations/MC-R8-12-cleanup-checklist.md`](evidence/08-r8-operations/MC-R8-12-cleanup-checklist.md) | Created; **NOT TESTED** — destructive AWS actions require owner/instructor approval |

## Requirement summary (R1–R8)

| Req. | Implemented / captured / reviewed state | Missing or not independently re-run |
|---|---|---|
| **R1 EC2** | Implemented deployment configuration; **captured + reviewed**: instance details, AMI ID (`MC-R1-04`), status checks, public `/health`; repository-derived public workflow procedure prepared in `MC-R1-05` | Run T1 from an external client using the current public origin; bootstrap transcript if required |
| **R2 VPC/network** | Captured + reviewed: VPC, both subnets, route tables, IGW route, SG rules; allowed paths shown; exact probe procedures prepared in `MC-R2-05/06` | Run blocked TCP 5432 and unauthorized SSH probes from a genuinely external, verified source |
| **R3 IAM** | Captured + reviewed: STS identity (`MC-R3-04`); policy simulation returns `ImplicitDeny` for restricted `iam:CreateUser` (`MC-R3-05`); role/app behavior and matrix documented | Simulation is not a real denied API request; exact attached policy/trust statements remain unavailable; seek instructor acceptance of restricted-action equivalent; `MC-R3-02` duplicate and `MC-R3-03` mislabeled |
| **R4 EBS** | Implemented EC2 override; captured + reviewed: attached data volume, mount/bind mount, snapshot, restored volume/mount/row, container-recreation persistence; mapping gap and stop/start procedure documented in `MC-R4-06/07` | Prove complete restored-volume ID → NVMe/mount → Compose mount → restored DB row chain; stop/start requires explicit owner approval and remains NOT TESTED |
| **R5 S3** | **Implemented** (`app/storage.py`, models/routes/templates/config/tests); captured + reviewed: bucket, versioning enabled, BPA all on, upload/download, two versions preserved under same key, role-authorized access | Optional strengthening only: direct unsigned object URL AccessDenied capture and explicit presigned-URL/expiry capture; live re-run not performed |
| **R6 Docker** | **Implemented** Dockerfile/Compose/override/.dockerignore; captured + reviewed existing deployment; isolated temporary-context Compose deployment verified in `MC-R6-11` (health, workflow, DB recreation, logs, retained volume) | Fresh clone/EC2 clean deployment not performed; image-size comparison optional; existing `MC-R6-08`–`10` overlap |
| **R7 AWS CLI** | **Implemented** executable read-only script; captured + reviewed: help/exit codes, EC2/EBS/S3 config outputs; five operations across two services; CLI vs console discussion in report | Independent live re-run (not performed) |
| **R8 Operations** | Captured + reviewed: baseline operations; isolated diagnosed DB failure/recovery in `MC-R8-10`; public pricing sources reviewed and estimate updated; cleanup checklist validation is non-destructive | Cleanup remains NOT TESTED; no Pricing Calculator export/account charges; live AWS operational re-run unavailable |

## Test summary (T1–T8)

Full details with goal, inputs/steps, expected, actual, outcome, date, and evidence links are in [`report/T1-T8-test-records.md`](report/T1-T8-test-records.md).

| Test | Outcome | Basis / missing |
|---|---|---|
| T1 Reachability | **Partial — not PASS; owner procedure NOT TESTED** | Public `/health` and attachment workflow captured; `MC-R1-05` requires current endpoint and owner execution |
| T2 Container cooperation | **PASS (captured; not independently re-run)** | `MC-R6-02`, `MC-R6-03`, `MC-R6-05`, `MC-R6-06` show services healthy/network/logs/non-root/health |
| T3 Persistence | **PASS for container recreation** | `MC-R6-07` row retained after `db` recreation; `MC-R6-04` shows EBS bind mount; EC2 stop/start not tested |
| T4 Storage protection | **PASS (captured; optional direct-denial/presign capture absent)** | `MC-R5-02/03/05/06/07` show versioning/BPA/upload/download/two versions; app/role access implemented and observed |
| T5 Recovery | **PASS with linkage limitation; mapping INCONCLUSIVE** | Snapshot/restored volume/mount/row captured, but full restored-volume-to-row chain is not proven; `MC-R4-06` documents gap |
| T6 Security | **Partial — NOT PASS** | IAM STS identity and restricted-action simulator captured; external blocked 5432/SSH probes in `MC-R2-05/06` are NOT TESTED |
| T7 Automation | **PASS (captured; not independently re-run)** | `MC-R7-01..04` outputs; executable read-only script inspected with validation/error handling |
| T8 Operational failure | **PASS for isolated local stack; production NOT TESTED** | `MC-R8-10` records health failure, useful diagnosis logs, recovery, and task persistence; production untouched |

## Evidence inventory by folder

### Baseline — `evidence/00-baseline/`

| Path | State | Recorded content / limitation |
|---|---|---|
| [`C1.1-aws-readonly-inventory.md`](evidence/00-baseline/C1.1-aws-readonly-inventory.md) | Captured documentation | Local read-only AWS inventory attempt blocked by `NoCredentials` (exit 253); documentation of blocker, not fresh AWS proof. Its R1–R4 table predates later captures; treat current status as in this index. |

### R1 — EC2 (`evidence/01-r1-ec2/`)

| Path | State | What it proves / limitation |
|---|---|---|
| [`MC-R1-01-ec2-instance-details.png`](evidence/01-r1-ec2/MC-R1-01-ec2-instance-details.png) | Captured, reviewed | Instance `i-07cebb64a1b4a26b3`, `t3.small`, `us-east-1a`, running, 3/3 checks, `LabRole`, VPC/public subnet, public `3.238.89.157`, private `10.20.1.170`. Does not show AMI ID or bootstrap log. |
| [`MC-R1-02-ec2-status-checks.png`](evidence/01-r1-ec2/MC-R1-02-ec2-status-checks.png) | Captured, reviewed | System/instance/EBS status checks passed. Point-in-time; no independent live re-check. |
| [`MC-R1-03-public-app-health.png`](evidence/01-r1-ec2/MC-R1-03-public-app-health.png) | Captured, reviewed | Public `/health` returns `{"database":"connected","status":"ok"}`. Not a full task workflow. |
| [`MC-R1-04-ec2-ami-details.png`](evidence/01-r1-ec2/MC-R1-04-ec2-ami-details.png) | Captured, reviewed; **untracked** | EC2 `describe-instances` output visibly includes the instance `ImageId` (AMI) and instance details. The screenshot also contains account/contact metadata; do not repeat it in public documentation. |
| [`MC-R1-05-public-task-workflow.txt`](evidence/01-r1-ec2/MC-R1-05-public-task-workflow.txt) | Procedure prepared; **NOT TESTED; untracked** | Repository-derived routes/fields, safe synthetic create/update/detail/list procedure, expected HTTP statuses and response checks. Current public endpoint unavailable; no requests were sent. |
| **Missing / not tested** | Not tested | Deployed create/update/list workflow; captured bootstrap transcript if required. |

### R2 — VPC/network (`evidence/02-r2-network/`)

| Path | State | What it proves / limitation |
|---|---|---|
| [`MC-R2-01-vpc-details.png`](evidence/02-r2-network/MC-R2-01-vpc-details.png) | Captured, reviewed | Custom VPC `vpc-013a17ff76dea6c59`, CIDR `10.20.0.0/16`. |
| [`MC-R2-02-subnets.png`](evidence/02-r2-network/MC-R2-02-subnets.png) | Captured, reviewed | Public subnet `10.20.1.0/24`, `us-east-1a`, public route table association. |
| [`MC-R2-02-subnets2.png`](evidence/02-r2-network/MC-R2-02-subnets2.png) | Captured, reviewed | Private subnet `10.20.2.0/24`, `us-east-1a`, private route table association. |
| [`MC-R2-03-route-tables.png`](evidence/02-r2-network/MC-R2-03-route-tables.png) | Captured, reviewed | Public route: local `10.20.0.0/16` + `0.0.0.0/0` → `igw-003ea406b77452827`. |
| [`MC-R2-03-route-tables2.png`](evidence/02-r2-network/MC-R2-03-route-tables2.png) | Captured, reviewed | Private route table: local route only (no IGW/NAT). |
| [`MC-R2-04-security-group.png`](evidence/02-r2-network/MC-R2-04-security-group.png) | Captured, reviewed | SG `sg-0c87bae3546ee0684` inbound HTTP 80 from `0.0.0.0/0`, SSH from prefix list + `154.181.132.135/32`, no 5432 rule. Prefix-list contents/rationale not expanded. |
| [`MC-R2-05-blocked-db-test.txt`](evidence/02-r2-network/MC-R2-05-blocked-db-test.txt) | Procedure prepared; **NOT TESTED; untracked** | External TCP/5432 probe and allowed HTTP control specified; current endpoint and genuinely external source unavailable. |
| [`MC-R2-06-blocked-ssh-test.txt`](evidence/02-r2-network/MC-R2-06-blocked-ssh-test.txt) | Procedure prepared; **NOT TESTED; untracked** | TCP/22 probe requires a confirmed source outside every authorized SG range; no current endpoint/source available. |
| **Missing / not tested** | Not tested | Actual external blocked-path results with date/command/output; source must be genuinely external and unauthorized. |

### R3 — IAM (`evidence/03-r3-iam/`)

| Path | State | What it proves / limitation |
|---|---|---|
| [`MC-R3-01-instance-role.png`](evidence/03-r3-iam/MC-R3-01-instance-role.png) | Captured, reviewed | `LabRole`, `LabInstanceProfile`, seven attached policies (3 customer-managed VocLab policies); names truncated, actions not shown. |
| [`MC-R3-02-role-permissions.png`](evidence/03-r3-iam/MC-R3-02-role-permissions.png) | Captured, reviewed — **duplicate** | Byte-identical to `MC-R3-01` (same SHA-256); not distinct permissions proof. |
| [`MC-R3-03-policy-details.png`](evidence/03-r3-iam/MC-R3-03-policy-details.png) | Captured, reviewed — **mislabeled** | Shows global IAM Policies list (1,655 policies), not `LabRole` policy details. |
| [`MC-R3-04-sts-caller-identity.png`](evidence/03-r3-iam/MC-R3-04-sts-caller-identity.png) | Captured, reviewed; **untracked** | STS caller identity shows an assumed `LabRole` session associated with the instance at capture time; not live-revalidated here. |
| [`MC-R3-05-denied-action-simulation.png`](evidence/03-r3-iam/MC-R3-05-denied-action-simulation.png) | Captured, reviewed; **untracked** | IAM policy simulator returns `ImplicitDeny` for restricted `iam:CreateUser`; simulation is not an actual denied API call. Assignment fallback makes this a reasonable equivalent, subject to instructor acceptance. |
| [`MC-R3-06-permission-matrix.md`](evidence/03-r3-iam/MC-R3-06-permission-matrix.md) | Documentation created | Required vs observed permission matrix with explicit gaps; not proof of actual policy actions. |
| **Remaining / conditional** | Not available | Exact attached policy JSON/trust details if permitted; do not make an actual restricted IAM mutation. |

### R4 — EBS (`evidence/04-r4-ebs/`)

| Path | State | What it proves / limitation |
|---|---|---|
| [`MC-R4-01-original-volume.png`](evidence/04-r4-ebs/MC-R4-01-original-volume.png) | Captured, reviewed | Data volume `vol-026424a47d8678b69`, 20 GiB, attached; also shows root/restore volumes. |
| [`MC-R4-02-snapshot-completed.png`](evidence/04-r4-ebs/MC-R4-02-snapshot-completed.png) | Captured, reviewed | Snapshot `snap-055ff8d0859a2e24e` completed 100%, 20 GiB, source data volume. |
| [`MC-R4-03-restored-volume.png`](evidence/04-r4-ebs/MC-R4-03-restored-volume.png) | Captured, reviewed | Restored volume `vol-09af7c0a174d357f0` created from snapshot and attached. |
| [`MC-R4-04-restore-mount.png`](evidence/04-r4-ebs/MC-R4-04-restore-mount.png) | Captured, reviewed | 20 GiB XFS device mounted at `/mnt/study-data`, plus another 20 GiB device unmounted; does not explicitly map mounted device to restored volume ID. |
| [`MC-R4-05-database-restore.png`](evidence/04-r4-ebs/MC-R4-05-database-restore.png) | Captured, reviewed | Restored `restore-test-db` container contains `tasks` and row `EBS-PERSISTENCE-TEST`. |
| [`MC-R4-06-restore-volume-mapping.txt`](evidence/04-r4-ebs/MC-R4-06-restore-volume-mapping.txt) | **INCONCLUSIVE; untracked** | Lists existing evidence and exact read-only mapping procedure; missing live Volume ID→NVMe serial→mount→Docker bind→restored-row proof. |
| [`MC-R4-07-ec2-stop-start-persistence.txt`](evidence/04-r4-ebs/MC-R4-07-ec2-stop-start-persistence.txt) | Procedure prepared; **NOT TESTED; untracked** | Owner-approved procedure only; production stop/start not authorized or performed. |
| **Remaining / not tested** | Open | Prove complete volume mapping; EC2 stop/start persistence requires explicit owner approval. Container-recreation evidence is cross-referenced under R6 (`MC-R6-07`). |

### R5 — S3 (`evidence/05-r5-s3/`)

**Implemented (repository inspection, not evidence):** `app/storage.py` uses boto3 default credential chain, `PutObject`, `GetObject`, presigned GET generation, no S3 delete, no static keys/public ACL; `app/models.py` defines one-to-one `TaskAttachment`; `app/routes.py` upload/download routes; validation allowlist/size limit/config optional; `.env.example`, `compose.yaml`, `requirements.txt` include boto3/S3 settings; `tests/test_attachments.py` uses fake S3.

| Path | State | Recorded content / limitation |
|---|---|---|
| [`C2.2-s3-attachment-design.md`](evidence/05-r5-s3/C2.2-s3-attachment-design.md) | Captured design documentation | Approved design decisions/prerequisites; historical design doc, not test evidence. |
| [`MC-R5-01-s3-bucket-created.png`](evidence/05-r5-s3/MC-R5-01-s3-bucket-created.png) | Captured, reviewed | Bucket created in `us-east-1`. |
| [`MC-R5-02-s3-versioning-enabled.png`](evidence/05-r5-s3/MC-R5-02-s3-versioning-enabled.png) | Captured, reviewed | Bucket versioning `Enabled`. |
| [`MC-R5-03-s3-block-public-access.png`](evidence/05-r5-s3/MC-R5-03-s3-block-public-access.png) | Captured, reviewed | Block Public Access `On`, all four settings enabled; no bucket policy shown. |
| [`MC-R5-05-s3-upload-success.png`](evidence/05-r5-s3/MC-R5-05-s3-upload-success.png) | Captured, reviewed; actual output captured | Public task page shows `s3-test-v1.txt`, `text/plain`, 90 B, download popup. |
| [`MC-R5-06-s3-download-success.png`](evidence/05-r5-s3/MC-R5-06-s3-download-success.png) | Captured, reviewed; actual output captured | Public task page shows replacement `s3-test-v2.txt`, 124 B, download popup. |
| [`MC-R5-07-s3-version-history.png`](evidence/05-r5-s3/MC-R5-07-s3-version-history.png) | Captured, reviewed; actual output captured | Role-authorized boto3 version listing shows two versions for `tasks/1/attachment` (124 latest, 90 previous) and `PASS: Previous S3 version is preserved`. |
| [`s3-test-v1.txt`](evidence/05-r5-s3/s3-test-v1.txt) / [`s3-test-v2.txt`](evidence/05-r5-s3/s3-test-v2.txt) | Captured input fixtures | 90 B and 124 B upload fixtures, not results. |
| **Missing / optional** | Missing | No `MC-R5-04` file exists (numbering skips). No direct unsigned object URL AccessDenied capture or explicit presigned-URL/expiry capture; presigned redirect implemented in code and download observed. No application authentication (documented limitation). |

### R6 — Docker (`evidence/06-r6-docker/`)

**Implemented (repository inspection):** `Dockerfile` (`python:3.12-slim`, requirements-first, non-root `app`, Gunicorn 2 workers/8000), `.dockerignore`, `compose.yaml` (`web`+`db`, health checks, restart policy, unpublished 5432, named volume), `compose.ec2.yaml` (EBS bind mount via `EBS_DATA_DIR`, host port 80 `!override`).

| Path | State | Recorded content / limitation |
|---|---|---|
| [`MC-R6-01-docker-build-measurement.txt`](evidence/06-r6-docker/MC-R6-01-docker-build-measurement.txt) | Captured measurement; reviewed | 303.49 s first timed build vs 1.99 s unchanged rebuild; pip layer 295.0 s fresh; image `sha256:6bf14be1...` 320,361,607 bytes; explicitly **not** cold-cache benchmark, no `--no-cache` baseline. |
| [`MC-R6-02-compose-health.png`](evidence/06-r6-docker/MC-R6-02-compose-health.png) | Captured, reviewed; actual output captured | Compose services healthy; db 5432 unpublished; web `0.0.0.0:80->8000`; `/health` 200 DB connected; initial non-sudo docker.sock permission error visible before successful sudo command. |
| [`MC-R6-03-non-root-user.png`](evidence/06-r6-docker/MC-R6-03-non-root-user.png) | Captured, reviewed; actual output captured | `exec web id` → `uid=999(app) gid=999(app)`. |
| [`MC-R6-04-ebs-bind-mount.png`](evidence/06-r6-docker/MC-R6-04-ebs-bind-mount.png) | Captured, reviewed; actual output captured | `/mnt/study-data/postgres` → `/var/lib/postgresql/data`; `findmnt` shows `/dev/nvme1n1` XFS at `/mnt/study-data`; public IP `3.218.143.114`. |
| [`MC-R6-05-compose-network.png`](evidence/06-r6-docker/MC-R6-05-compose-network.png) | Captured, reviewed; actual output captured | Both containers attached to `student-study-planner_default`. |
| [`MC-R6-06-service-logs.png`](evidence/06-r6-docker/MC-R6-06-service-logs.png) | Captured, reviewed; actual output captured | Normal web access/health logs and PostgreSQL checkpoint logs. |
| [`MC-R6-07-db-recreation-persistence.png`](evidence/06-r6-docker/MC-R6-07-db-recreation-persistence.png) | Captured, reviewed; actual output captured | Row `EBS-PERSISTENCE-TEST` survives `up -d --force-recreate db`; container persistence only, not EC2 stop/start. |
| [`MC-R6-08-failure-detection.png`](evidence/06-r6-docker/MC-R6-08-failure-detection.png) | Captured, reviewed | Manual `stop web`, `Exited (0)`, restart, healthy, `/health` 200; no diagnosis/log cause. |
| [`MC-R6-09-service-recovery.png`](evidence/06-r6-docker/MC-R6-09-service-recovery.png) | Captured, reviewed — **overlap** | Same terminal transcript as R6-08 with different highlighting; adds no independent proof. |
| [`MC-R6-10-health-after-recovery.png`](evidence/06-r6-docker/MC-R6-10-health-after-recovery.png) | Captured, reviewed — **overlap** | Same transcript again; adds no independent proof. |
| [`MC-R6-11-clean-deployment.txt`](evidence/06-r6-docker/MC-R6-11-clean-deployment.txt) | Captured; isolated local verification **PASS; untracked** | Temporary build context from selected current repo files; Compose build/start, health, task workflow, DB-container recreation, logs, named volume. Not a fresh clone or EC2 deployment; test volume retained. |
| **Remaining / optional** | Open | Fresh-clone/EC2 clean deployment not performed; image-size comparison optional; live re-run not performed. Failure diagnosis/recovery is separately captured in `MC-R8-10`. |

### R7 — AWS CLI (`evidence/07-r7-aws-cli/` + script)

**Implemented (repository inspection):** [`scripts/aws/inspect-resources.sh`](../../scripts/aws/inspect-resources.sh) tracked executable `100755`; read-only EC2/EBS/S3 operations; default credential chain; help/inputs/exit codes/validation/error handling; no embedded credentials.

| Path | State | Recorded content / limitation |
|---|---|---|
| [`MC-R7-01-aws-cli-help.png`](evidence/07-r7-aws-cli/MC-R7-01-aws-cli-help.png) | Captured, reviewed; actual output captured | Help text with options, examples, exit codes. |
| [`MC-R7-02-ec2-inventory.png`](evidence/07-r7-aws-cli/MC-R7-02-ec2-inventory.png) | Captured, reviewed; actual output captured | Script shows EC2 instance and EBS volume inventory (continued/truncated at bottom, continued in R7-03). |
| [`MC-R7-03-ebs-inventory.png`](evidence/07-r7-aws-cli/MC-R7-03-ebs-inventory.png) | Captured, reviewed; actual output captured | Script shows all three volumes and snapshot inventory. |
| [`MC-R7-04-s3-configuration.png`](evidence/07-r7-aws-cli/MC-R7-04-s3-configuration.png) | Captured, reviewed; actual output captured | Script shows S3 versioning `Enabled` and all four Block Public Access settings true. |
| **Missing** | Missing | Independent live re-run (not performed); CLI-vs-Console explanation now documented in report. |

### R8 — Operations (`evidence/08-r8-operations/`)

| Path | State | Recorded content / limitation |
|---|---|---|
| [`MC-R8-01-ec2-status-checks.png`](evidence/08-r8-operations/MC-R8-01-ec2-status-checks.png) | Captured, reviewed | Instance running/status `ok`; query label alignment confusing; duplicates R1-02 informationally. |
| [`MC-R8-02-cloudwatch-cpu-metrics.png`](evidence/08-r8-operations/MC-R8-02-cloudwatch-cpu-metrics.png) | Captured, reviewed | CloudWatch `CPUUtilization` average/maximum datapoints. No alarms evidenced. |
| [`MC-R8-03-docker-runtime-metrics.png`](evidence/08-r8-operations/MC-R8-03-docker-runtime-metrics.png) | Captured, reviewed | `docker stats` CPU/memory/network/block I/O/PIDs for db and web. |
| [`MC-R8-04-compose-health-status.png`](evidence/08-r8-operations/MC-R8-04-compose-health-status.png) | Captured, reviewed | Compose services healthy; duplicates R6-02 informationally. |
| [`MC-R8-05-ebs-cost-inventory.png`](evidence/08-r8-operations/MC-R8-05-ebs-cost-inventory.png) | Captured, reviewed | EBS inventory: 8 GiB root + two 20 GiB gp3 volumes; cost input, not an estimate. |
| [`MC-R8-06-ebs-snapshot-inventory.png`](evidence/08-r8-operations/MC-R8-06-ebs-snapshot-inventory.png) | Captured, reviewed | Snapshot `snap-055ff8d0859a2e24e` completed; cost input. |
| [`MC-R8-07-s3-versioning-status.png`](evidence/08-r8-operations/MC-R8-07-s3-versioning-status.png) | Captured, reviewed | S3 versioning `Enabled`; initial empty-variable command error then successful output; duplicates R5-02 informationally. |
| [`MC-R8-08-s3-block-public-access.png`](evidence/08-r8-operations/MC-R8-08-s3-block-public-access.png) | Captured, reviewed | All four Block Public Access settings true; duplicates R5-03. |
| [`MC-R8-09-s3-storage-inventory.png`](evidence/08-r8-operations/MC-R8-09-s3-storage-inventory.png) | Captured, reviewed | S3 listing one object `tasks/1/attachment`, 124 B; current object only, not versions; cost input. |
| [`MC-R8-10-diagnosed-failure-recovery.txt`](evidence/08-r8-operations/MC-R8-10-diagnosed-failure-recovery.txt) | Isolated local test **PASS; untracked** | DB service stopped in isolated stack; health returned 503/unhealthy; logs diagnosed name-resolution failure; recovery returned healthy/200 and preserved task. No production service touched. |
| [`MC-R8-11-cost-estimate.md`](evidence/08-r8-operations/MC-R8-11-cost-estimate.md) | Documentation updated; estimate only | Public T3/EBS/IPv4 pricing sources checked; S3 planning rate and calculator-specific estimate remain unverified; not actual charges. |
| [`MC-R8-12-cleanup-checklist.md`](evidence/08-r8-operations/MC-R8-12-cleanup-checklist.md) | Documentation created; **NOT TESTED** | Checklist requires explicit approval; no AWS cleanup executed. |
| [`MC-R8-13-cleanup-checklist-validation.md`](evidence/08-r8-operations/MC-R8-13-cleanup-checklist-validation.md) | Non-destructive review complete; cleanup **NOT TESTED; untracked** | Checklist items classified as verified historical, not verified, approval-gated, or destructive. No cleanup or current AWS inventory performed. |
| **Remaining / not tested** | Open | Cleanup execution requires approval; no account billing review or Pricing Calculator export; no current live AWS operational re-run. |

## `evidence/09-research/`

Contains only `.gitkeep`. Research decision records and measurement summary were placed in [`research/`](research/) and are indexed above; no separate research evidence files were added under `evidence/09-research/`.

## Remaining gaps and owner-required actions

1. **R1/T1:** execute `MC-R1-05` with the current public endpoint; separately capture AMI ID and a bootstrap transcript only if available.
2. **R2/T6:** execute `MC-R2-05/06` from a genuinely external source; include current endpoint context, command, expected/actual result, and date without recording private source addresses.
3. **R3/T6:** simulation is captured as the safe equivalent for the lab-restricted mutation; seek instructor acceptance. Capture actual role policy/trust details read-only only if permitted.
4. **R4/T3:** obtain the explicit restored-volume mapping from authorized live inspection; perform EC2 stop/start only with explicit owner approval.
5. **R6/R8/T8:** isolated deployment and failure/recovery are recorded in `MC-R6-11` and `MC-R8-10`; fresh clone/EC2 deployment remains untested. Do not remove overlapping R6-08/09/10 files.
6. **R8 cost/cleanup:** produce a configuration-specific Pricing Calculator estimate (S3 rate remains a planning assumption); execute cleanup only after approval and mark checklist items with actual date/result.
7. **Report/submission placeholders:** confirm six-member roster and fill every contribution-log row with task/date/commit/evidence; complete AI-assistance declaration; optionally create final package/ZIP and PDF if required by the course. No placeholders were filled with invented names, contributions, dates, or prices.

## Previously performed work versus fresh evidence

Archived AWS descriptions, audits, runbooks, screenshots, and Milestone B evidence are historical or point-in-time records, not live Milestone C verification. Previously reported persistence/stop-start/snapshot/restore and network tests from earlier sessions are not current proof unless represented by the actual files listed above and reviewed. The local pytest run (92 passed) uses SQLite/fake S3 and is not PostgreSQL/S3/AWS integration evidence. The isolated Compose verification is local evidence only and does not establish current AWS state.

## Revision history

- C0.1–C0.2: workspace and initial requirement tracking created.
- C1.1: local read-only AWS inventory blocked by `NoCredentials`; blocker record saved.
- C2.1–C2.2: S3 attachment integration reconnaissance and design documented.
- Later work: S3 attachments implemented with tests; R1–R7 evidence screenshots captured; `scripts/aws/inspect-resources.sh` added; `MC-R6-01-docker-build-measurement.txt` added.
- 2026-12-16 tracking reconciliation: replaced stale planned filenames with actual files and recorded gaps (previously noted R6/R8 files as untracked).
- 2026-12-17 final documentation reconciliation: QA confirmed all 18 R6/R8 PNGs tracked at HEAD `4238bee`, clean pre-edit tree, and reviewed; reconciled README/status/index, added final report, T1–T8 test records, architecture diagram, three research decisions, measurement summary, permission matrix, cost estimate, untested cleanup checklist, and final submission checklist. No existing evidence image or AWS resource was modified.
- 2026-12-17 Stage 1 closure attempt: added T1/R2/R4 owner procedures and status records; recorded actual isolated local R6 deployment and R8 failure/recovery; updated IAM/cost analysis; classified cleanup checklist non-destructively. No AWS resources were accessed or changed; Stage 1 remains incomplete.
