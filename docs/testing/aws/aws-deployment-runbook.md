# AWS Deployment Runbook (Planning Only)

**Status:** Planning only. **No AWS resource was created, modified, or inspected while writing this document**, and no AWS API call was executed for it.
**Target region:** `us-east-1`
**Baseline:** [`aws-environment-audit.md`](./aws-environment-audit.md) — read-only audit dated 2026-12-12
**Related design:** [`docs/architecture/aws-architecture.dot`](../../architecture/aws-architecture.dot) / `.png`, [`docs/proposal/proposal.md`](../../proposal/proposal.md)
**Assignment:** [`docs/project-specification.pdf`](../../project-specification.pdf)

> **How to read this document.** Labels: **[REQ]** assignment requirement; **[OBS]** observed lab fact from the audit; **[PLAN]** proposed design, not implemented; **[UNVERIFIED]** permission/quota/behaviour not tested; **[APPROVAL]** explicit operator decision required before acting. This document contains **no measured costs, no resource IDs, no quota numbers, and no test results**; nothing here proves a resource exists.

---

## 0. Prerequisites and current state

| Item | State |
|---|---|
| Application | Flask + SQLAlchemy + PostgreSQL; task create/list/filter/update/delete; `/health`; 30 local tests pass |
| Local containers | `Dockerfile` + `compose.yaml` (`web`, `db`); both healthy; verified in [`B3.1-docker-postgres-integration.md`](../B3.1-docker-postgres-integration.md) |
| Attachments / S3 code | **Not implemented** — no `boto3` dependency and no upload route |
| AWS deployment | **Not deployed** — planning only |
| AWS CLI | Installed (`aws-cli/2.43.7`) |
| Region | `us-east-1` |
| Default VPC / EC2 / EBS / snapshots / S3 | Default VPC only; **no** instance, volume, snapshot, or bucket |
| `LabRole` / `LabInstanceProfile` | Both exist; 7 managed policies, 0 inline; policy contents not read |

**Design consistency:** the proposal, the DOT diagram, and this runbook agree on a `10.0.0.0/16` VPC with `10.0.1.0/24` public and `10.0.2.0/24` private subnets, one `t3.small` instance, SG ports 80/22 and no 5432. The DOT diagram is a **proposed** design, not deployment evidence.

---

## 1. Design summary

| Component | Proposed value | Notes |
|---|---|---|
| VPC | `10.0.0.0/16`, DNS hostnames/support enabled | Separate from the default VPC `172.31.0.0/16`; never modify or delete the default VPC |
| Public subnet | `10.0.1.0/24`, `us-east-1a`, `MapPublicIpOnLaunch=true` set explicitly | Hosts the EC2 instance |
| Private subnet | `10.0.2.0/24`, `us-east-1a`, `MapPublicIpOnLaunch=false` set explicitly | Documented internal-tier placement; **no baseline workload**, no NAT, no automatic public IPv4 |
| Internet Gateway | 1, attached to the new VPC | Only the public route table references it |
| Public route table | `10.0.0.0/16 → local`, `0.0.0.0/0 → IGW`; associated with the public subnet | Explicit association |
| Private route table | `10.0.0.0/16 → local` only; associated with the private subnet | No `0.0.0.0/0` route, no NAT Gateway |
| Application SG | Ingress 80 from an approved source, 22 from an approved admin CIDR; egress default | See §7 for HTTP policy |
| Database SG | **Not required in the baseline** — PostgreSQL is a container on the same host and its port is never published. "Two levels" = unpublished container port + no 5432 SG ingress | A DB SG would only be needed for an optional second instance |

**Public IPv4 (planned):** the demo endpoint needs a public IPv4. Preferred: set `MapPublicIpOnLaunch=true` on the public subnet **before** launch. Fallback: pass `--associate-public-ip-address` to `run-instances`. An auto-assigned public IPv4 changes on every stop/start; an Elastic IP remains an approval item. Validate presence before any reachability test (§3.3).

**Traffic path:** browser → Internet → IGW → public route table → EC2 public IP:80 → Docker published port → `web` container → `db:5432` over the Compose network only.

**Single AZ:** one AZ keeps EBS attachment simple (a volume attaches only within its AZ) and matches the single-instance design.

---

## 2. Deployment order and approval gates

Gates are **independent and phase-specific**. Approving decision 1 (execute) does **not** approve decisions 2–11. Each later decision must be confirmed immediately before its phase; in particular, the Compose override (5), the S3 use case (6), account-level BPA (7), the IAM denied test (8), and snapshot retention/deletion (10) are separate approvals.

| Phase | Step | Depends on | Creates | Approval immediately before |
|---|---|---|---|---|
| 0 | Start lab; confirm identity, region, credit; run dry-run probes | — | Nothing | **Decision 1** |
| 1 | Create VPC, subnets, IGW, route tables, SG; set subnet public-IP attributes | 0 | Network | **Decisions 3, 4, 11** |
| 2 | Resolve AMI; launch EC2 with `LabInstanceProfile`; verify public IPv4 | 1 | Instance | **Decision 2**; **9** only if an Elastic IP is chosen (default: none) |
| 3 | Create, attach, format, mount EBS; add `compose.ec2.yaml`; deploy containers | 2 | Volume + containers | **Decision 5** (Compose override and EC2-only env values) |
| 4 | Validate T1–T3, T6, T8 | 3 | Nothing | None (read-only/validation) |
| 5 | Create S3 bucket, BPA, versioning, encryption; run version tests | 0 | Bucket + objects | **Decision 6**; **7** only for account-level BPA |
| 6 | IAM evaluation; denied-action test | 2 | Nothing | **Decision 8** |
| 7 | Snapshot data volume; restore to a new volume; verify; clean up restore volume | 4 | Snapshot + volume | No new approval to create/restore; **10** before deleting |
| 8 | Capture evidence; cost check; cleanup | All | Nothing | **10** for snapshot deletion; explicit confirmation before terminating/deleting the stack |

Phases 5 and 6 are independent of 3–4 and may run in parallel if time is short.

---

## 3. Commands by phase

All commands are **planned and unexecuted**. `<...>` marks values resolved at deploy time. Every command is region-explicit and uses `--query`/`--output` to keep evidence small.

### 3.1 Phase 0 — preflight (creates nothing)

```bash
aws sts get-caller-identity --region us-east-1
aws ec2 describe-vpcs --region us-east-1 --query 'Vpcs[].{Id:VpcId,Cidr:CidrBlock,Default:IsDefault}'
aws ec2 describe-instance-types --instance-types t3.small --region us-east-1 \
  --query 'InstanceTypes[].{Type:InstanceType,vCPU:VCpuInfo.DefaultVCpus,Mem:MemoryInfo.SizeInMiB}'
aws ec2 run-instances --dry-run --image-id <ami> --instance-type t3.small ...   # DryRunOperation = permitted, creates nothing
```

`--dry-run` returns `DryRunOperation` when permitted and `UnauthorizedOperation` when denied; it **creates nothing**. If a planned action is denied, stop and record the blocker — do not attempt workarounds that create IAM resources or embed credentials.

### 3.2 Phase 1 — networking

```bash
aws ec2 create-vpc --cidr-block 10.0.0.0/16 --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=study-planner-vpc}]'
aws ec2 modify-vpc-attribute --vpc-id <vpc> --enable-dns-hostnames
aws ec2 create-subnet --vpc-id <vpc> --cidr-block 10.0.1.0/24 --availability-zone us-east-1a
aws ec2 create-subnet --vpc-id <vpc> --cidr-block 10.0.2.0/24 --availability-zone us-east-1a
aws ec2 modify-subnet-attribute --subnet-id <public-subnet> --map-public-ip-on-launch
aws ec2 modify-subnet-attribute --subnet-id <private-subnet> --no-map-public-ip-on-launch
aws ec2 create-internet-gateway
aws ec2 attach-internet-gateway --vpc-id <vpc> --internet-gateway-id <igw>
aws ec2 create-route-table --vpc-id <vpc>                      # public
aws ec2 create-route --route-table-id <public-rt> --destination-cidr-block 0.0.0.0/0 --gateway-id <igw>
aws ec2 associate-route-table --subnet-id <public-subnet> --route-table-id <public-rt>
aws ec2 create-route-table --vpc-id <vpc>                      # private (local route only)
aws ec2 associate-route-table --subnet-id <private-subnet> --route-table-id <private-rt>
aws ec2 create-security-group --group-name study-planner-app --description "HTTP + restricted SSH" --vpc-id <vpc>
# preferred: restricted HTTP source CIDR (campus egress range or a known /32)
aws ec2 authorize-security-group-ingress --group-id <sg> --protocol tcp --port 80 --cidr <approved-http-cidr>
aws ec2 authorize-security-group-ingress --group-id <sg> --protocol tcp --port 22 --cidr <approved-admin-cidr>
# fallback ONLY with the separate temporary public-demo approval; revoke as soon as the demo ends
aws ec2 authorize-security-group-ingress --group-id <sg> --protocol tcp --port 80 --cidr 0.0.0.0/0
aws ec2 revoke-security-group-ingress --group-id <sg> --protocol tcp --port 80 --cidr 0.0.0.0/0
# validation (read-only): expect public=true, private=false
aws ec2 describe-subnets --subnet-ids <public-subnet> <private-subnet> \
  --query 'Subnets[].{Id:SubnetId,AZ:AvailabilityZone,MapPublicIp:MapPublicIpOnLaunch}'
```

### 3.3 Phase 2 — EC2 instance

```bash
aws ec2 describe-images --owners amazon --filters 'Name=name,Values=al2023-ami-*-x86_64' \
  --query 'reverse(sort_by(Images,&CreationDate))[0].[ImageId,Name]'
aws ec2 run-instances --image-id <ami> --instance-type t3.small --key-name vockey \
  --iam-instance-profile Name=LabInstanceProfile --security-group-ids <sg> --subnet-id <public-subnet> \
  --block-device-mappings '[{"DeviceName":"/dev/xvda","Ebs":{"VolumeSize":8,"VolumeType":"gp3","DeleteOnTermination":true}}]'
# validation: a public IPv4 must be present before any reachability test
aws ec2 describe-instances --instance-ids <id> \
  --query 'Reservations[0].Instances[0].{PublicIp:PublicIpAddress,PrivateIp:PrivateIpAddress,Subnet:SubnetId,State:State.Name}' --output json
aws ec2 stop-instances --instance-ids <id>   # cost control between sessions
```

If `PublicIp` is empty or `null`, stop before testing reachability: re-check `MapPublicIpOnLaunch`, or terminate/re-launch with `--associate-public-ip-address`.

**Bootstrap:** user data installs Docker Engine + the Compose plugin, clones the repository, writes a host `.env` from lab-supplied values, and starts Compose. No secrets in user data or the repository. SSH key `vockey` comes from the lab's AWS Details and is never committed.

### 3.4 Phase 3 — EBS and containers

The pre-created EBS volume is the PostgreSQL data device. Use a **separate `compose.ec2.yaml` override** so the base `compose.yaml` and local named-volume behaviour stay unchanged.

| Step | Action |
|---|---|
| 1 | Create 20 GiB `gp3` in the instance's AZ (`us-east-1a`) |
| 2 | Attach; Nitro exposes it as an NVMe device (`/dev/nvme1n1`), not `/dev/xvdf` — identify with `lsblk`, never guess |
| 3 | `mkfs.ext4` **only** on the new empty device; verify size/model first |
| 4 | Mount at `/mnt/study-data`; record the `blkid` UUID |
| 5 | Persist in `/etc/fstab` by UUID with `nofail` |
| 6 | Make the mount writable by PostgreSQL's UID (verify with `docker run --rm postgres:16-alpine id postgres`; do not assume) |

Proposed override (file **not created** in this planning task):

```yaml
services:
  db:
    volumes:
      - /mnt/study-data/postgres:/var/lib/postgresql/data
```

Compose merges `volumes` entries by container mount path, so the override replaces the named-volume entry at `/var/lib/postgresql/data` on EC2 only. Every EC2 Compose command must load both files, in this order, or set `COMPOSE_FILE` once:

```bash
# from the repository root on the EC2 host
docker compose -f compose.yaml -f compose.ec2.yaml config
docker compose -f compose.yaml -f compose.ec2.yaml build
docker compose -f compose.yaml -f compose.ec2.yaml up -d
docker compose -f compose.yaml -f compose.ec2.yaml ps
docker compose -f compose.yaml -f compose.ec2.yaml logs -f web db
docker compose -f compose.yaml -f compose.ec2.yaml down

# equivalent for the rest of the shell session
export COMPOSE_FILE=compose.yaml:compose.ec2.yaml
docker compose ps
```

Before starting, assert that `config` shows the bind source `/mnt/study-data/postgres` at `/var/lib/postgresql/data` and no active `postgres_data` mount. Use the same file list for `down` and `logs`; a plain `docker compose down` resolves only the base file. **Never** add `-v`.

```bash
aws ec2 create-volume --availability-zone us-east-1a --size 20 --volume-type gp3
aws ec2 attach-volume --volume-id <data-vol> --instance-id <id> --device /dev/sdf
aws ec2 describe-volumes --volume-ids <data-vol>
```

On the instance: `lsblk`, `blkid`, `mkfs.ext4`, `mount`, `df -h`, then the persistence checks below.

| Persistence check | Procedure | Expected |
|---|---|---|
| Container recreation | Create a task; `... up -d --force-recreate web`; reload | Task still present |
| Compose down/up | `... down` (never `-v`), then `... up -d` | Task still present |
| EC2 stop/start | Stop, start, wait for status checks, re-check mount and task | Volume reattaches; data intact; **public IP may change** |

**Explanation to record [REQ]:** the container writable layer is ephemeral and disappears on recreation; the bind mount maps to a host path; the EBS volume is the durable block device behind that path, independent of container lifecycle but tied to the instance's AZ.

### 3.5 Phase 5 — S3

Bucket name must be globally unique — **do not hardcode** an unverified name. Create in `us-east-1` without a `LocationConstraint`; enable all four Block Public Access flags, versioning, and SSE-S3; keep the bucket policy absent.

```bash
aws s3api create-bucket --bucket <unique-name> --region us-east-1
aws s3api put-public-access-block --bucket <unique-name> \
  --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
aws s3api put-bucket-versioning --bucket <unique-name> --versioning-configuration Status=Enabled
aws s3api put-bucket-encryption --bucket <unique-name> \
  --server-side-encryption-configuration '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}'
aws s3api get-public-access-block --bucket <unique-name>
aws s3api get-bucket-versioning --bucket <unique-name>
aws s3api list-object-versions --bucket <unique-name>
aws s3 presign s3://<unique-name>/demo/sample.txt --expires-in 300
```

| Step | Command | Expected evidence |
|---|---|---|
| Upload v1 | `aws s3 cp sample.txt s3://<bucket>/demo/sample.txt` | `list-objects-v2` shows key |
| Retrieve | `aws s3 cp s3://<bucket>/demo/sample.txt -` | Content matches |
| Upload v2 | Edit file, copy to the same key | `list-object-versions` shows two VersionIds |
| Fetch prior version | `aws s3api get-object --bucket <bucket> --key demo/sample.txt --version-id <v1> v1-copy.txt` | v1 content restored locally |
| Restore prior version | `aws s3 cp v1-copy.txt s3://<bucket>/demo/sample.txt` | Current object equals v1 content |
| Controlled access | `aws s3 presign ... --expires-in 300` then `curl` | 200 within window; expiry afterwards is expected |

Presigned URLs are signed with temporary lab credentials and stop working when the session ends — generate them minutes before the demo.

**Account-level BPA [APPROVAL]:** the audit found it not configured. Enabling it changes an account-wide setting and may be denied by guardrails; the plan does not depend on it because bucket-level flags cover the requirement.

**S3 vs EBS [REQ R5]:** EBS holds PostgreSQL's live database files (single-writer, block-level, attached to one instance in one AZ). S3 holds study documents (objects, versioned, durable, HTTPS access, independent of instance lifecycle). Mixing them would expose the database or pay block-storage prices for rarely read files.

**Application-integration gap [OBS]:** the app has no attachment feature and no `boto3`. R5 requires a defined use case, not necessarily UI upload.

| Option | Meaning | Trade-off | Approval |
|---|---|---|---|
| **A. CLI/operational workflow** | Use the bucket for exports/backups; demonstrate upload/retrieve/versioning via CLI | Minimal change; satisfies "operational workflow"; no in-app attachment UX | No code change |
| **B. In-app attachments** | Add `boto3`, upload/download routes, metadata columns, tests using the instance role | Matches the stated MVP ("attach study documents"); more work and a DB migration or `init-db` change | **[APPROVAL]** code change in a later task |

The deployment is independent of that decision; option B can be added without changing the infrastructure.

### 3.6 Phase 6 — IAM evaluation

`LabRole` has 7 attached managed policies (three lab guardrail `VocLabPolicy1/2/3`, plus `AmazonSSMManagedInstanceCore`, `AmazonEKSClusterPolicy`, `AmazonEC2ContainerRegistryReadOnly`, `AmazonEKSWorkerNodePolicy`) and 0 inline policies. Policy **documents were not read**.

```bash
aws iam get-instance-profile --instance-profile-name LabInstanceProfile
aws iam get-role --role-name LabRole
aws iam list-attached-role-policies --role-name LabRole
aws iam get-policy-version --policy-arn <arn> --version-id <v>   # summarise, do not paste full policy
```

On the instance, `aws sts get-caller-identity` must show `assumed-role/LabRole/...` — proof the workload uses the role, not embedded keys. Allowed-action test: `aws s3 ls` and `aws ec2 describe-volumes`. **Denied-action test [APPROVAL]:** an unpermitted write such as `aws iam create-user` is a real write expected to fail; run it once only with explicit approval and record the exact `AccessDenied`. A safer alternative is `ec2 run-instances --dry-run` or a read denied by policy — decide before deployment.

If `LabRole` cannot perform a required S3 action, **do not** create policies, embed keys, or copy session credentials onto the instance; stop and report the blocker.

### 3.7 Phase 7 — snapshot and restore

| Step | Action |
|---|---|
| 1 | Quiesce writes: `docker compose -f compose.yaml -f compose.ec2.yaml stop db` (or take a consistent checkpoint) |
| 2 | `aws ec2 create-snapshot --volume-id <data-volume> --description "study planner postgres data"` |
| 3 | `aws ec2 wait snapshot-completed --snapshot-ids <snap>` |
| 4 | Create a **new** volume from the snapshot **in the same AZ** |
| 5 | Attach as a second device; mount read-only at `/mnt/restore-check` |
| 6 | Verify a sentinel task row or a file checksum |
| 7 | Record evidence, then detach/delete the restore volume; snapshot deletion follows decision 10 |

**Fallback [UNVERIFIED / REQ]:** the specification warns that snapshot restore may be restricted. If `create-volume --snapshot-id` is denied, capture the exact error and use the instructor-approved substitute: a documented `pg_dump`/`tar` backup to S3 and a restore test into a fresh container/volume, clearly labelled as an alternative, not as EBS restore evidence.

### 3.8 Phase 8 — cleanup

Order matters because resources cannot be deleted while referenced.

1. `docker compose -f compose.yaml -f compose.ec2.yaml down` on the instance (keep the data volume until evidence is accepted).
2. Terminate the EC2 instance; wait for `terminated`.
3. Delete the restore-check volume, then the 20 GiB data volume after evidence is accepted; delete the snapshot after review (**[APPROVAL]**).
4. Delete S3 objects **and all versions/delete markers**, then the bucket.
5. Delete the app security group (only after the instance is gone).
6. Disassociate/delete the custom route tables, detach and delete the IGW, delete both subnets, then the VPC. **Never delete the default VPC.**
7. Release any approved Elastic IP.
8. Verify with `describe-*` that no billable resource remains; record the sanitized output.
9. Note that the lab stops EC2 automatically, but EBS and S3 persist and consume lab credit.

**Cost-control defaults:** stop the instance between sessions; delete the restore volume immediately; keep the bucket small; snapshot only when needed; no NAT Gateway, no Elastic IP, no load balancer.

---

## 4. Validation tests (assignment T1–T8)

| ID | Test | Planned method | Pass criterion |
|---|---|---|---|
| T1 | Reachability | Confirm a non-empty instance `PublicIp` (§3.3), then browser/curl `http://<public-ip>/health`; create a task | Public IPv4 present; HTTP 200 `{"status":"ok",...}`; task visible |
| T2 | Container cooperation | `docker compose ... ps`, logs, `/health` | 2 services up/healthy; web↔db queries work |
| T3 | Persistence | Recreate web; `down`/`up` with both `-f` files; EC2 stop/start | Task survives each step |
| T4 | Storage protection | S3 version list + presigned URL | Prior version retrievable; URL works only within expiry |
| T5 | Recovery | EBS snapshot → new volume → verify record (or approved fallback) | Data present in restored volume, or blocker documented |
| T6 | Security | Allowed path (browser→80; web→db); blocked (external 5432; SSH outside approved CIDR); IAM allowed/denied | 1 allowed pass, 2 blocked passes, denial captured |
| T7 | Automation | Run the CLI script with `--help`/dry-run and one real evidence query | Verifiable output, safe errors |
| T8 | Operational failure | Stop/kill the web container; diagnose with `ps`/logs; restart | Service restored, cause explained |

**No test result may be written until observed; this document records none.**

---

## 5. Evidence to capture

- **Sanitized CLI JSON/text** for VPC; subnets (`MapPublicIpOnLaunch` true/false); route tables (private has no default route); IGW attachment; SG rules (including any temporary public 80 rule and its later removal); instance (AMI/type/AZ/profile/SG/subnet and public IPv4 presence); volumes; snapshot; bucket settings.
- **Sanitized shell output:** `lsblk`, `df -h`, `mount`, `blkid`, `ss -ltn` (no 5432), `docker compose -f compose.yaml -f compose.ec2.yaml config/ps`, `docker stats`, health response, trimmed container logs. The `config` output should show the EBS bind mount at `/var/lib/postgresql/data`.
- **Test table** with goal, steps, expected, actual, pass/fail, date, and evidence file — one row per T1–T8 and per R2 path test.
- **Screenshots** of the app, S3 version history, and snapshot/restore verification.
- **Redaction:** mask the 12-digit account ID, public IPs, approved SSH/HTTP CIDRs, key fingerprint, and any session token; never capture environment variables or credentials. Store evidence under `docs/testing/evidence/b4.x/` (not created yet).

---

## 6. Cost assumptions and warnings

The proposal's table is a **provisional public-list-price estimate**, not an AWS Academy bill and not a measurement. It assumes `us-east-1`, 730 EC2 hours, one `t3.small`, 8 GiB root + 20 GiB gp3 data, a 20 GiB standard snapshot, 5 GiB S3 Standard, and one public IPv4 — about **USD 22.19/month**. It excludes request charges, data transfer out, taxes, and surplus CPU-credit charges. Pricing references are in the [proposal](../../proposal/proposal.md); confirm lab credit, region, and actual sizes before deployment. Cost Explorer/billing is restricted in Learner Lab, so label all costs as estimates and use the lab credit display.

---

## 7. Risks, lab restrictions, and HTTP exposure

| Restriction / risk | Impact | Mitigation |
|---|---|---|
| IAM user/role/policy creation restricted | Cannot create a custom least-privilege role | Use `LabInstanceProfile`/`LabRole`; document permissions; stop if insufficient |
| Sessions up to ~4 hours; EC2 stopped at session end | Demo must fit in a session; public IP may change | Rebuild/restart scripted; re-read IP; keep evidence in Git |
| EBS/S3 persist across sessions | Data survives; lab credit continues to be consumed | Snapshot/cleanup discipline; monitor credit |
| Billing/Cost Explorer restricted | No measured AWS bill | Pricing Calculator + lab credit; label costs as estimates |
| CloudWatch metrics/alarms may be blocked | R8 monitoring evidence could be thin | `docker stats`, `docker ps`, logs, EC2 status checks |
| Presigned URLs expire with session | Demo link dies at session end | Generate shortly before demo; expiry ≤ 300 s |
| Snapshot restore may be restricted | T5 evidence at risk | Capture the error; use the approved `pg_dump`/`tar` alternative and document it honestly |
| Guardrails `VocLabPolicy1/2/3` unknown | Allowed actions unproven | Dry-run probes before deployment; no assumptions |
| Port 80 open to `0.0.0.0/0` (fallback) | App has no authentication | Restricted CIDR by default; if temporary public access is approved, time-box it, use synthetic data only, and revoke immediately |
| SSH exposed to wrong CIDR | Brute-force / unauthorized access | Exact `/32`; prefer SSM; disable 22 if SSM is verified |
| Wrong device formatted | Root filesystem destroyed | Verify with `lsblk` (size/model) before `mkfs` |
| PostgreSQL bind-mount ownership mismatch | DB fails to start | Verify UID with the actual image; `chown` the mount |
| `docker compose down -v` | EBS data deleted | Never use `-v` on EC2 |
| `fstab` error | Instance unreachable | Use UUID + `nofail` |
| Credentials committed | Account compromise | `.gitignore` covers `.env`, `.aws/`, keys; review diffs; clear shell history |

**HTTP exposure policy [REQ R1, APPROVAL]:**

- A **restricted source CIDR is the default plan** — campus egress or a specific `/32`. Port 80 is never opened beyond what the demo needs.
- Opening 80 to `0.0.0.0/0` requires a **separate, explicit, temporary approval**. It is limited to the demonstration window and must be revoked immediately afterwards with `aws ec2 revoke-security-group-ingress`, with before/after evidence.
- The app has **no authentication**: use **synthetic data only** — no real student records, personal data, emails, or credentials.
- HTTP is unencrypted; do not submit secrets through the page. HTTPS is out of scope.

**Alternative admin path [PLAN, UNVERIFIED]:** `LabRole` includes `AmazonSSMManagedInstanceCore`, and Amazon Linux 2023 ships the SSM agent, so Session Manager could replace inbound 22. Test it before removing port 22; do not assume it works.

---

## 8. Decisions requiring approval

| # | Decision | Options | Recommendation | Required immediately before |
|---|---|---|---|---|
| 1 | Proceed with any AWS action | Execute in a dedicated task vs remain planning-only | Execute with a time box and teardown | Phase 0 |
| 2 | EC2 instance type | `t3.small` vs `t3.micro` | `t3.small`; confirm quota first | Phase 2 |
| 3 | SSH source CIDR | Specific `/32` vs campus range vs SSM-only | `/32` or SSM-only; **value must be supplied** | Phase 1 |
| 4 | HTTP exposure mode | Restricted campus CIDR/`/32` vs `0.0.0.0/0` | **Restricted CIDR by default**; **value must be supplied** | Phase 1 |
| 4b | Temporary public HTTP window | Separate approval to open `0.0.0.0/0` for the demo | Only if a restricted source is impractical; time-boxed and revoked | Before opening and again before the demo |
| 5 | Compose EC2 override | Create `compose.ec2.yaml` vs edit base `compose.yaml` vs no EBS bind (fails R4) | **Separate `compose.ec2.yaml`**; base untouched | Phase 3 |
| 6 | S3 use case | CLI/operational workflow vs in-app attachments | Decide before Milestone C; option B is stronger for the MVP | Phase 5 |
| 7 | Account-level S3 BPA | Enable vs leave as-is | Leave as-is (bucket-level suffices); enabling changes account-wide settings | Phase 5, only if chosen |
| 8 | Denied-action IAM test | `iam create-user` (expected deny) vs dry-run/read | Prefer `--dry-run`/read; `create-user` only with explicit approval | Phase 6 |
| 9 | Elastic IP | Allocate vs rely on a changing public IP | Do not allocate (idle charge) | Phase 2 |
| 10 | Snapshot retention and deletion | Delete after evidence vs keep for demo | Keep until Milestone C evidence is accepted, then delete | Phases 7–8 |
| 11 | AZ choice | `us-east-1a` vs another available AZ | `us-east-1a`; confirm instance-type availability at deploy time | Phase 1 |

---

## 9. Non-actions in this planning task

- No `aws` command was run; the AWS environment is unchanged since the audit.
- No resource was created, modified, started, stopped, attached, detached, or deleted.
- No IAM user, role, or policy was created.
- No application source, `Dockerfile`, `compose.yaml`, or deployment configuration was modified.
- No credential values, session tokens, real account identifiers, or observed public/private IP addresses were written here; the `10.0.0.0/16` ranges are private design CIDRs.
- No commit or push was performed.

**Next step:** obtain approval for decision 1 only, then start Phase 0. Each later phase stops at its own gate in §2. In particular, do not create `compose.ec2.yaml`, start S3 integration work, run the IAM denied test, or delete a snapshot without the separate approval listed for that decision. This document authorizes no AWS action.
