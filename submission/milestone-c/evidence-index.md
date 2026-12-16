# Milestone C evidence index

**Workspace tasks:** C0.1 (workspace creation); C0.2 (requirement coverage); C1.1 (read-only AWS inventory and R1–R4 evidence review); C2.1 (S3 integration reconnaissance, accepted); C2.2 (S3 attachment design decisions)  
**Workspace created:** 2026-12-16  
**Status:** Planning and tracking index only. No Milestone C evidence has been captured or verified yet. C1.1 live AWS inspection was blocked by missing credentials; see the C1.1 review below and `evidence/00-baseline/C1.1-aws-readonly-inventory.md`. C2.1 reconnaissance was accepted and C2.2 documented the approved MVP S3 attachment design in `evidence/05-r5-s3/C2.2-s3-attachment-design.md`; no S3 feature or evidence exists yet.

This index tracks the planned Milestone C evidence for requirements R1–R8, the test-case coverage requirements, and the three required research decisions. The filenames below are **planned**; they do not exist until captured and reviewed. Explanatory requirements may be recorded in the report or test records rather than new screenshots. Do not treat this index, the Milestone B package, or archived AWS documents as current-state proof.

## Status values

| Status | Meaning |
|---|---|
| `PENDING_REVALIDATION` | Earlier work or artifacts are reported to exist, but current state and/or raw evidence have not been reviewed and freshly verified. |
| `PENDING_IMPLEMENTATION` | The required capability, integration, or script is missing. |
| `PENDING_CAPTURE` | Implementation or prior work may exist, but the required evidence or documentation has not yet been captured and recorded. |
| `VERIFIED_AND_RECORDED` | Actual, current evidence exists, has been reviewed, and is linked/recorded here. |

**Current verified count:** 0. Nothing is marked `VERIFIED_AND_RECORDED` until its actual evidence is reviewed.

## Previously performed work versus fresh Milestone C evidence

| Area | Previously reported work (not current proof) | Fresh Milestone C evidence |
|---|---|---|
| R1 EC2 | Previously deployed and tested. | None captured. Current instance state and public endpoint require live revalidation; bootstrap/installation steps and AMI/instance-type rationale are pending report tracking. |
| R2 VPC/network | Resources were created and network tests were reported successful previously. | None organized or reviewed. Raw test evidence must be organized and checked. |
| R3 IAM | `LabInstanceProfile`/`LabRole` were inspected; an IAM policy read was denied. | None reviewed. Permission matrix and allowed/denied evidence remain to be captured/checked. |
| R4 EBS | Data volume, persistence, EC2 stop/start, snapshot, and restore database test were successfully performed in previous sessions. | None organized or reviewed. Revalidate existing resources and organize available evidence; do not recreate resources. Storage-layer explanation (container writable storage vs Docker volume vs EBS-backed storage) pending. |
| R5 S3 | Not implemented; application S3 integration is missing. | None exists. |
| R6 Docker | `Dockerfile` and Compose already contain useful improvements. | Two tracked improvements (non-root execution; dependency-layer caching), clean deployment, measured comparison, build/logs/troubleshooting/restart-recreation evidence are missing. Evaluate existing improvements; do not assume new Docker changes are necessary. |
| R7 AWS CLI | No project-specific reusable operations script exists. | None exists. At least three meaningful operations across at least two AWS services and the CLI-versus-Console explanation remain pending. |
| R8 Operations | No consolidated Milestone C operations package exists. | EC2 status/metrics or CloudWatch metrics, Docker health/status, relevant service logs, failure/recovery evidence, consolidated cost analysis, and tested cleanup checklist remain to be completed. |

Archived AWS descriptions, audits, runbooks, screenshots, and Milestone B evidence are historical or point-in-time records. They are not live Milestone C verification.

## C2.1–C2.2 S3 attachment design (2026-12-16)

- **C2.1 — S3 integration reconnaissance:** accepted. The read-only review of the current local working tree identified the existing task model/routes/templates/config/tests/Compose setup and the absence of boto3, attachment routes, attachment metadata, or S3 configuration. No files were changed in C2.1.
- **C2.2 — S3 attachment design decisions:** documented in `evidence/05-r5-s3/C2.2-s3-attachment-design.md`. The approved MVP design is a separate one-to-one `TaskAttachment` metadata table (metadata only in PostgreSQL; stable key `tasks/<task_id>/attachment`; short-lived presigned GET URLs with 300-second default; provisional 5 MB configurable upload limit; boto3 default credential chain/EC2 instance role; Block Public Access enabled with no public ACLs; task deletion removes metadata only and retains S3 objects/versions; optional S3 configuration at startup; no application authentication documented as an MVP security limitation).
- **Unresolved prerequisites:** bucket name/region selection; bucket existence, versioning, and Block Public Access verification; `LabInstanceProfile` `s3:PutObject`/`s3:GetObject` verification; boto3 credential access from inside the EC2 `web` container; final upload file-type policy.
- **Evidence status:** documentation only. No application/infrastructure changes and no R5 evidence captured; R5 remains `PENDING_IMPLEMENTATION`.

## C1.1 read-only AWS inventory review (2026-12-16)

**Result:** `BLOCKED`. The read-only check `aws sts get-caller-identity --region us-east-1 --output json` failed with `NoCredentials` (exit code 253). No authenticated AWS API calls were made, so identity/region, EC2, VPC, IAM profile association, EBS, snapshot/restore resources, and the current application endpoint could not be inspected. No AWS resource state is claimed or changed. Full blocker record and safe manual commands are in `evidence/00-baseline/C1.1-aws-readonly-inventory.md`.

**Classification values:** `VERIFIED` = current Milestone C evidence captured and inspected (none); `MISSING` = no evidence artifact exists; `STALE` = only older historical/point-in-time evidence exists; `BLOCKED` = current verification/capture requires live AWS access that failed with `NoCredentials`.

### R1 classification

| Evidence item / tracking location | Classification | Reason |
|---|---|---|
| `evidence/01-r1-ec2/MC-R1-01-ec2-instance-details.png` | `STALE` | Only the older Milestone B point-in-time instance-details screenshot exists; no current Milestone C capture; live revalidation blocked. |
| `evidence/01-r1-ec2/MC-R1-02-ec2-status-checks.png` | `BLOCKED` | Live EC2 status checks require authenticated API access; `NoCredentials`; no capture exists. |
| `evidence/01-r1-ec2/MC-R1-03-public-app-health.png` | `BLOCKED` | Current public IP cannot be resolved live and old public IPs must not be assumed valid; no capture exists. |
| `evidence/01-r1-ec2/MC-R1-04-public-task-workflow.png` | `BLOCKED` | Deployed EC2 workflow requires the live reachable endpoint; `NoCredentials` prevented verification; no capture exists. |
| `report/` — R1 bootstrap and server installation steps | `MISSING` | No report/test-record entry exists; live bootstrap state cannot be verified while AWS access is blocked. |
| `report/` — R1 AMI and instance type selection rationale | `MISSING` | No report entry exists; current AMI/instance type cannot be observed while AWS access is blocked. |

### R2 classification

| Evidence item / tracking location | Classification | Reason |
|---|---|---|
| `evidence/02-r2-network/MC-R2-01-vpc-and-subnets.png` | `STALE` | Older Milestone B point-in-time VPC/subnet screenshots exist; no current Milestone C capture; live revalidation blocked. |
| `evidence/02-r2-network/MC-R2-02-public-route-to-igw.png` | `STALE` | Older Milestone B point-in-time public route screenshot exists; no current capture; live revalidation blocked. |
| `evidence/02-r2-network/MC-R2-03-private-route-local-only.png` | `STALE` | Older Milestone B point-in-time private route screenshot exists; no current capture; live revalidation blocked. |
| `evidence/02-r2-network/MC-R2-04-security-group-inbound.png` | `STALE` | Older Milestone B point-in-time security-group screenshot exists; no current capture; live revalidation blocked. |
| `evidence/02-r2-network/MC-R2-05-allowed-http-test.txt` | `MISSING` | No raw allowed-http test record exists in the workspace; prior reported success is not current evidence; live revalidation blocked. |
| `evidence/02-r2-network/MC-R2-06-blocked-db-test.txt` | `MISSING` | No raw blocked-database test record exists in the workspace; prior reported success is not current evidence; live revalidation blocked. |
| `evidence/02-r2-network/MC-R2-07-blocked-ssh-test.txt` | `MISSING` | No raw blocked-SSH test record exists in the workspace; prior reported success is not current evidence; live revalidation blocked. |

### R3 classification

| Evidence item / tracking location | Classification | Reason |
|---|---|---|
| `evidence/03-r3-iam/MC-R3-01-instance-profile.png` | `STALE` | Historical archive records refer to `LabInstanceProfile`/`LabRole`, but no current Milestone C screenshot exists and live association cannot be checked while AWS access is blocked. |
| `evidence/03-r3-iam/MC-R3-02-sts-identity.txt` | `BLOCKED` | The read-only `sts get-caller-identity` attempt failed with `NoCredentials`; no identity evidence captured. |
| `evidence/03-r3-iam/MC-R3-03-allowed-action.txt` | `BLOCKED` | Live allowed-action testing requires authenticated AWS access; `NoCredentials`; no capture exists. |
| `evidence/03-r3-iam/MC-R3-04-denied-action.txt` | `BLOCKED` | Live denied-action/restriction testing requires authenticated AWS access; prior reported denial is not current evidence. Restricted policies were not requested. |
| `evidence/03-r3-iam/MC-R3-05-permission-matrix.md` | `MISSING` | No permission matrix document exists; live workload/S3 permission verification is blocked. |

### R4 classification

| Evidence item / tracking location | Classification | Reason |
|---|---|---|
| `evidence/04-r4-ebs/MC-R4-01-ebs-volume-attachment.png` | `BLOCKED` | Existing EBS resources must be reused and inspected live; `NoCredentials`; no Milestone C artifact exists. |
| `evidence/04-r4-ebs/MC-R4-02-ebs-mount.txt` | `BLOCKED` | Mount state requires live instance/EBS inspection; `NoCredentials`; no Milestone C artifact exists. |
| `evidence/04-r4-ebs/MC-R4-03-container-recreation-persistence.txt` | `BLOCKED` | Prior reported test cannot be revalidated or captured without AWS/instance access; no artifact exists. |
| `evidence/04-r4-ebs/MC-R4-04-ec2-stop-start-persistence.txt` | `BLOCKED` | Prior reported stop/start test cannot be revalidated without AWS access; no artifact exists. Resources were not stopped or started. |
| `evidence/04-r4-ebs/MC-R4-05-snapshot-status.png` | `BLOCKED` | Existing snapshot state requires live EBS API inspection; `NoCredentials`; no artifact exists. |
| `evidence/04-r4-ebs/MC-R4-06-restore-volume-database-check.txt` | `BLOCKED` | Existing restore-test resources require live EBS/database inspection; `NoCredentials`; no artifact exists. |
| `report/` — R4 storage-layer explanation | `MISSING` | No report/test-record explanation exists yet; conceptual explanation can be authored without AWS, but must match the actual observed architecture. |

## R1 — EC2: cloud compute and application delivery

**Initial requirement status:** `PENDING_REVALIDATION`  
**Baseline note:** Previously deployed and tested. Current state and endpoint require live revalidation; no Milestone C evidence has been reviewed.

| Planned evidence / tracking location | What it must prove | Initial status |
|---|---|---|
| `evidence/01-r1-ec2/MC-R1-01-ec2-instance-details.png` | Live instance details: AMI, instance type, Region/AZ, state, subnet/network, IAM instance profile, security group, and public/private IP as applicable. | `PENDING_REVALIDATION` |
| `evidence/01-r1-ec2/MC-R1-02-ec2-status-checks.png` | Live EC2 instance/system status checks and instance state. | `PENDING_REVALIDATION` |
| `evidence/01-r1-ec2/MC-R1-03-public-app-health.png` | Public EC2 application endpoint `/health` reachable and returning HTTP 200, without exposing secrets. | `PENDING_REVALIDATION` |
| `evidence/01-r1-ec2/MC-R1-04-public-task-workflow.png` | A user reaches the deployed EC2 application and completes a meaningful task workflow (for example, create/update/retrieve). | `PENDING_REVALIDATION` |
| `report/` — R1 bootstrap and server installation steps (no new screenshot required) | Documented server installation/bootstrap steps used to prepare EC2 and run the Compose stack (for example, package/Docker installation, repository acquisition, environment configuration without secrets, and service startup), grounded in live/reviewed evidence. | `PENDING_CAPTURE` |
| `report/` — R1 AMI and instance type selection rationale (no new screenshot required) | Documented AMI selection (base OS/support) and instance type/resource sizing rationale, with measured/estimated assumptions distinguished and Region/AZ stated. | `PENDING_CAPTURE` |

## R2 — VPC and network isolation

**Initial requirement status:** `PENDING_REVALIDATION`  
**Baseline note:** Resources were created and network tests were reported successful previously. Raw test evidence must be organized and checked; no Milestone C evidence has been reviewed.

| Planned evidence file | What it must prove | Initial status |
|---|---|---|
| `evidence/02-r2-network/MC-R2-01-vpc-and-subnets.png` | Custom VPC, public subnet, private subnet, CIDR ranges, AZ placement, and public-IP assignment settings. | `PENDING_REVALIDATION` |
| `evidence/02-r2-network/MC-R2-02-public-route-to-igw.png` | Public route table has the local route and `0.0.0.0/0` to the Internet Gateway, associated with the public subnet. | `PENDING_REVALIDATION` |
| `evidence/02-r2-network/MC-R2-03-private-route-local-only.png` | Private route table has local routing only, no IGW/NAT route, and is associated with the private subnet. | `PENDING_REVALIDATION` |
| `evidence/02-r2-network/MC-R2-04-security-group-inbound.png` | Security group inbound rules allow only necessary ports/sources (for example, HTTP and restricted admin access) and have no inbound database port 5432 rule. | `PENDING_REVALIDATION` |
| `evidence/02-r2-network/MC-R2-05-allowed-http-test.txt` | Allowed-path test with command/steps, expected result, and actual result (for example, public browser/HTTP access to the application). | `PENDING_REVALIDATION` |
| `evidence/02-r2-network/MC-R2-06-blocked-db-test.txt` | Blocked-path test showing an external connection attempt to the database port fails, with command, expected result, and actual result. | `PENDING_REVALIDATION` |
| `evidence/02-r2-network/MC-R2-07-blocked-ssh-test.txt` | Blocked-path test showing SSH from an unauthorized source fails/times out, with command, expected result, and actual result. | `PENDING_REVALIDATION` |

## R3 — IAM and access control

**Initial requirement status:** `PENDING_REVALIDATION`  
**Baseline note:** `LabInstanceProfile`/`LabRole` were inspected and an IAM policy read was denied. The permission matrix and allowed/denied evidence remain to be captured/checked; no Milestone C evidence has been reviewed.

| Planned evidence file | What it must prove | Initial status |
|---|---|---|
| `evidence/03-r3-iam/MC-R3-01-instance-profile.png` | The EC2 instance is associated with the expected instance profile/role, verified live. | `PENDING_REVALIDATION` |
| `evidence/03-r3-iam/MC-R3-02-sts-identity.txt` | STS caller identity/role used for authorized operations, with sensitive values redacted and no credentials shown. | `PENDING_REVALIDATION` |
| `evidence/03-r3-iam/MC-R3-03-allowed-action.txt` | A permitted action succeeds, with the exact command/context, expected result, and actual result. | `PENDING_CAPTURE` |
| `evidence/03-r3-iam/MC-R3-04-denied-action.txt` | A denied action fails as expected under least-privilege testing or an equivalent documented restriction test, with command/context, expected result, and actual result. | `PENDING_CAPTURE` |
| `evidence/03-r3-iam/MC-R3-05-permission-matrix.md` | Permission matrix for team operations, the EC2 workload, and S3 access; least-privilege rationale; why roles are preferred over embedded access keys; references to allowed/denied evidence. | `PENDING_CAPTURE` |

## R4 — EBS: persistent block storage and recovery

**Initial requirement status:** `PENDING_REVALIDATION`  
**Baseline note:** Data volume, persistence, EC2 stop/start, snapshot, and restore database test were successfully performed in previous sessions. Do not recreate these resources; revalidate existing resource state and organize the available evidence. No Milestone C evidence has been reviewed.

| Planned evidence file | What it must prove | Initial status |
|---|---|---|
| `evidence/04-r4-ebs/MC-R4-01-ebs-volume-attachment.png` | Separate EBS data volume attached to the EC2 instance in the same Availability Zone, with size, type, device, and state. | `PENDING_REVALIDATION` |
| `evidence/04-r4-ebs/MC-R4-02-ebs-mount.txt` | The volume is formatted and mounted at the documented mount point, with device/mount confirmation and no unintended root-volume fallback. | `PENDING_REVALIDATION` |
| `evidence/04-r4-ebs/MC-R4-03-container-recreation-persistence.txt` | A saved record/file remains available after container recreation using the EBS-backed persistent data location. | `PENDING_REVALIDATION` |
| `evidence/04-r4-ebs/MC-R4-04-ec2-stop-start-persistence.txt` | Data remains available and mounted after EC2 stop/start and container restart. | `PENDING_REVALIDATION` |
| `evidence/04-r4-ebs/MC-R4-05-snapshot-status.png` | EBS snapshot of the data volume exists and shows completed/available status with identifying details. | `PENDING_REVALIDATION` |
| `evidence/04-r4-ebs/MC-R4-06-restore-volume-database-check.txt` | Restore from snapshot to a new volume succeeds and a sample record/file/database check verifies recovered data. | `PENDING_REVALIDATION` |
| `report/` — R4 storage-layer explanation (no new screenshot required) | Explain the difference between (1) container writable storage (ephemeral layer tied to the container lifecycle and lost when that container is recreated), (2) Docker volumes (host-managed persistent storage that survives container recreation but normally lives on the Docker host's filesystem), and (3) EBS-backed persistent storage (a separate network-attached block volume outside the instance root volume's lifecycle, used for PostgreSQL via the `compose.ec2.yaml` bind mount, persistent across EC2 stop/start and snapshot/restore). | `PENDING_CAPTURE` |

## R5 — S3: object storage, versioning, and protected sharing

**Initial requirement status:** `PENDING_IMPLEMENTATION`  
**Baseline note:** Not implemented. Application S3 integration is missing; no bucket or attachment workflow is claimed. The approved MVP design decisions and unresolved prerequisites are recorded in `evidence/05-r5-s3/C2.2-s3-attachment-design.md` (C2.2); design documentation is not implementation or evidence.

| Planned evidence file | What it must prove | Initial status |
|---|---|---|
| `evidence/05-r5-s3/MC-R5-01-private-bucket-settings.png` | Bucket exists with Block Public Access enabled (and relevant ownership/encryption settings) for the defined storage use case. | `PENDING_IMPLEMENTATION` |
| `evidence/05-r5-s3/MC-R5-02-versioning-enabled.png` | Bucket versioning is enabled. | `PENDING_IMPLEMENTATION` |
| `evidence/05-r5-s3/MC-R5-03-object-upload.txt` | An object is uploaded to the bucket, with command/result evidence and no secrets. | `PENDING_IMPLEMENTATION` |
| `evidence/05-r5-s3/MC-R5-04-object-versions.txt` | Version history demonstrates at least one prior version after the object is changed/overwritten. | `PENDING_IMPLEMENTATION` |
| `evidence/05-r5-s3/MC-R5-05-authorized-download.txt` | Controlled authorized access (presigned URL or role-authorized application access) retrieves the object successfully. | `PENDING_IMPLEMENTATION` |
| `evidence/05-r5-s3/MC-R5-06-restricted-download.txt` | Unauthorized/public direct object access is denied/restricted. | `PENDING_IMPLEMENTATION` |
| `evidence/05-r5-s3/MC-R5-07-task-attachment-upload.png` | Application workflow uploads a task attachment to S3 and records the association. | `PENDING_IMPLEMENTATION` |
| `evidence/05-r5-s3/MC-R5-08-task-attachment-download.png` | Application workflow retrieves/downloads the task attachment through controlled access. | `PENDING_IMPLEMENTATION` |

## R6 — Docker: complete multi-container solution

**Initial requirement status:** `PENDING_REVALIDATION`  
**Baseline note:** `Dockerfile` and Compose already contain useful improvements (slim Python base, dependency-layer caching, non-root execution, health checks, restart policy, internal-only database port, and the EC2 Compose override). Evaluate the existing improvements and complete measured comparison/evidence; do not assume new Docker changes are necessary. No Milestone C evidence has been reviewed.

**Two image/runtime quality improvements explicitly tracked:**

| Tracked improvement | Existing implementation to evaluate | What must be evidenced | Initial status |
|---|---|---|---|
| Improvement 1 — non-root execution | `Dockerfile` creates the `app` user and runs the container as `USER app`. | Explanation of the security/runtime benefit and confirmation of the effective runtime user, recorded in the report/test record; no new screenshot required. | `PENDING_REVALIDATION` |
| Improvement 2 — dependency-layer caching | `Dockerfile` copies `requirements.txt` and installs dependencies before copying application source. | Explanation of the build-caching benefit and at least one measured comparison (for example, image size and/or repeated build behavior) via MC-R6-01/MC-R6-02 or a report/test record. | `PENDING_CAPTURE` |

At least one measured comparison is required and must label measured results separately from estimates and opinions; MC-R6-02 is the planned measured image-size comparison.

**R6 coverage mapping:** build (MC-R6-01), logs/health/status (MC-R6-03), troubleshooting and restart/recreation (MC-R6-04), clean deployment from the documented repository (MC-R6-05). Explanatory material belongs in the report/test records; do not create new screenshots unless genuinely required.

| Planned evidence / tracking location | What it must prove | Initial status |
|---|---|---|
| `evidence/06-r6-docker/MC-R6-01-docker-build-measurement.txt` | Recorded build measurement (commands, timing/layer/cache behavior) for the existing Dockerfile improvements, clearly labeling measured results. | `PENDING_CAPTURE` |
| `evidence/06-r6-docker/MC-R6-02-image-size-comparison.txt` | Measured image-size comparison supporting at least one quality improvement, with honest comparison method and labels. | `PENDING_CAPTURE` |
| `evidence/06-r6-docker/MC-R6-03-compose-health-and-logs.png` | Compose services running/healthy, health-check status, representative web/db logs, and service/network configuration evidence. | `PENDING_CAPTURE` |
| `evidence/06-r6-docker/MC-R6-04-container-recovery-test.txt` | Troubleshooting, restart/recreation, and recovery test for a container crash/stop/health failure scenario, with diagnosis commands, recovery steps, and verified result. | `PENDING_CAPTURE` |
| `evidence/06-r6-docker/MC-R6-05-clean-deployment.txt` | Evidence of a clean deployment from the documented repository (fresh build/start from clean state), with commands, expected vs actual results, health/status check, and any troubleshooting observed. | `PENDING_CAPTURE` |
| `report/` — R6 Docker improvements and comparison (no new screenshot required) | Explanation of the two tracked improvements (non-root execution and dependency-layer caching), the measured comparison, and current remaining limitations; clearly distinguished from measured evidence. | `PENDING_CAPTURE` |

## R7 — AWS CLI and repeatable operations

**Initial requirement status:** `PENDING_IMPLEMENTATION`  
**Baseline note:** A project-specific reusable operations script is still missing. R7 still requires at least three meaningful CLI operations spanning at least two AWS services; the planned EC2, EBS, and S3 operations (MC-R7-02, MC-R7-03, MC-R7-04) satisfy this breadth once captured.

| Planned evidence / tracking location | What it must prove | Initial status |
|---|---|---|
| `evidence/07-r7-aws-cli/MC-R7-01-script-help.txt` | The reusable script exists, documents inputs/expected results/safe error handling, and prints help without exposing credentials. | `PENDING_IMPLEMENTATION` |
| `evidence/07-r7-aws-cli/MC-R7-02-ec2-operation.txt` | Script executes a meaningful EC2 operation (for example, read-only describe/status) and produces a verifiable result. | `PENDING_IMPLEMENTATION` |
| `evidence/07-r7-aws-cli/MC-R7-03-ebs-operation.txt` | Script executes a meaningful EBS operation (for example, volume/snapshot inspection) and produces a verifiable result. | `PENDING_IMPLEMENTATION` |
| `evidence/07-r7-aws-cli/MC-R7-04-s3-operation.txt` | Script executes a meaningful S3 operation once S3 exists, with a verifiable result and safe error handling. | `PENDING_IMPLEMENTATION` |
| `report/` — R7 AWS CLI versus Management Console explanation (no new screenshot required) | Explain at least one advantage and at least one limitation of AWS CLI compared with the AWS Management Console, and link the at least three meaningful CLI operations across at least two AWS services to their captured evidence. | `PENDING_CAPTURE` |

## R8 — Operations, reliability, and cost awareness

**Initial requirement status:** `PENDING_CAPTURE` for operations evidence and cost analysis; cleanup checklist testing remains `PENDING_IMPLEMENTATION`.  
**Baseline note:** Failure/recovery evidence, consolidated cost analysis, and cleanup checklist remain to be completed.

**Required R8 observability coverage:**

- **EC2 status/metrics or CloudWatch metrics (where accessible):** `MC-R8-01-ec2-status.png` — `PENDING_CAPTURE`; must show live EC2 status checks/metrics or accessible CloudWatch metric evidence.
- **Docker health/status:** `MC-R8-02-docker-stats.txt` — `PENDING_CAPTURE`; must show Compose service health/status and stats (with `MC-R6-03-compose-health-and-logs.png` as supporting evidence).
- **Relevant service logs:** `MC-R8-02-docker-stats.txt` and/or `MC-R6-03-compose-health-and-logs.png` — `PENDING_CAPTURE`; must include representative `web` and `db` service logs, with secrets excluded.

| Planned evidence file | What it must prove | Initial status |
|---|---|---|
| `evidence/08-r8-operations/MC-R8-01-ec2-status.png` | Live EC2 status checks/metrics or CloudWatch metrics where accessible. | `PENDING_CAPTURE` |
| `evidence/08-r8-operations/MC-R8-02-docker-stats.txt` | Docker/Compose health and service status, stats, and relevant `web`/`db` service logs. | `PENDING_CAPTURE` |
| `evidence/08-r8-operations/MC-R8-03-failure-diagnosis.txt` | A defined realistic failure scenario with diagnosis steps, commands, and actual observations. | `PENDING_CAPTURE` |
| `evidence/08-r8-operations/MC-R8-04-recovery-result.txt` | Recovery steps, actual result, verification outcome, and pass/fail record. | `PENDING_CAPTURE` |
| `evidence/08-r8-operations/MC-R8-05-cost-estimate.md` | Estimated-cost table covering EC2 runtime, EBS, S3, snapshots, and potentially chargeable network resources; assumptions and pricing region stated; estimates separated from measurements. | `PENDING_CAPTURE` |
| `evidence/08-r8-operations/MC-R8-06-cleanup-checklist.md` | Potential hidden charges and a tested cleanup checklist, with no unapproved paid services or destructive actions. | `PENDING_IMPLEMENTATION` |

## T2 — Container cooperation requirement

**Initial status:** `PENDING_CAPTURE`  
**Required evidence:** In addition to Compose service health/status and representative logs, T2 explicitly requires evidence that the `web` and `db` services communicate successfully (for example, a DB-backed application request/query over the internal Compose network to `db:5432`, with port 5432 unpublished). Record the goal, input/steps, expected output, actual result, pass/fail outcome, date, and evidence reference in a test record/report; no new screenshot is required unless needed for clarity. Supporting planned evidence: `MC-R6-03-compose-health-and-logs.png`, `MC-R6-05-clean-deployment.txt`, and the T2 test record/report — all pending.

## Research decisions and measurement

**Initial research status:** `PENDING_CAPTURE` — all three decisions and the measurement summary remain pending. Each decision must include the decision question, at least two feasible alternatives, criteria, at least one reliable source, evidence labeled measured/estimated/opinion, choice and justification, and limitations. At least one decision must be supported by a small measurement or experiment; distinguish measured data from estimates and opinions.

| Planned document | What it must prove | Initial status |
|---|---|---|
| `research/decision-01-compute-choice.md` | Reasoned compute choice (for example, EC2 versus managed compute) with alternatives, criteria, sources, labeled evidence, justification, and limitations. | `PENDING_CAPTURE` |
| `research/decision-02-storage-choice.md` | Reasoned storage choice (for example, EBS versus S3 for the application's data types) with alternatives, criteria, sources, labeled evidence, justification, and limitations. | `PENDING_CAPTURE` |
| `research/decision-03-deployment-topology.md` | Reasoned deployment topology choice (for example, public/private placement or single EC2 Compose stack versus alternatives) with alternatives, criteria, sources, labeled evidence, justification, and limitations. | `PENDING_CAPTURE` |
| `research/measurement-summary.md` | Small measurement/experiment supporting at least one decision, with repeatable method and clear separation of measured results, estimates, and opinions. | `PENDING_CAPTURE` |

## Final deliverables tracking

The `report/` and `final/` directories are reserved for pending Milestone C deliverables. No report, PDF, or ZIP has been created in C0.1.

- Final technical report (~5–10 pages) with required sections and appendices: pending.
- Final AWS architecture diagram showing actual deployed resources and data flows: pending.
- Final packaged submission/archive and organized README updates: pending.
- Test-case evidence for T1–T8, cost analysis, references, individual contribution table, and AI-assistance declaration: pending.
- Evidence review and status updates in this index: pending.
