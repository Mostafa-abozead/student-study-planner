# AWS Environment Audit (Read-Only)

**Audit date:** 2026-12-12
**Region audited:** `us-east-1` (`AWS_REGION` and `AWS_DEFAULT_REGION` were both set to `us-east-1` in the process environment)
**Mode:** Read-only AWS API calls only (`describe-*`, `list-*`, safe `get-*`). Nothing was created, modified, started, stopped, attached, detached, deleted, or otherwise changed.
**Result:** Authentication succeeded as an assumed role in an AWS Academy Learner Lab account. The lab contains **only the default VPC and default networking**; there is **no custom VPC, no EC2 instance, no EBS volume, no snapshot, and no S3 bucket** in the audited region. No AWS-side permission denial occurred.

> **Document history.** This file merges the former B4.1 AWS environment audit and B4.1.1 AWS CLI installation note. A first audit attempt was blocked locally before the AWS API boundary because the CLI and credentials were absent; after the CLI was installed and a lab session was available, the audit was re-run successfully. The inventory below is the authoritative, dated result. Re-verify it at deployment time — a Learner Lab can be reset.

---

## 1. Summary

| Question | Answer |
|---|---|
| Is the AWS CLI installed? | **Yes** — `aws-cli/2.43.7` at `~/.local/bin/aws` (see §3). |
| Is a credential provider available to this process? | **Yes** — temporary lab credentials supplied through environment variables; a session token is present. Values were never read, printed, or written. |
| Did `aws sts get-caller-identity` succeed? | **Yes.** |
| Configured region | `us-east-1` (confirmed from environment; also passed explicitly to every call). |
| VPC state | Exactly **one VPC**: the **default** VPC `vpc-0f76746b95a29b4f4` (`172.31.0.0/16`). **No custom VPC.** |
| Compute state | **Zero** EC2 instances. |
| Block storage state | **Zero** EBS volumes, **zero** owned EBS snapshots. |
| Object storage state | **Zero** S3 buckets in the account. |
| Identity state | `LabInstanceProfile` → `LabRole` exists and is usable; 24 IAM roles present (mostly AWS service-linked and lab-managed). |
| Any AWS-side AccessDenied? | **No.** Every attempted call succeeded except an account-level S3 public-access-block read, which returned `NoSuchPublicAccessBlockConfiguration` (configuration absent, not a permission error). |
| Any resource changed? | **No.** All operations were read-only. |

**Bottom line:** the lab is a clean default environment. Everything the target architecture needs — custom VPC, public/private subnets, instance, data volume, bucket — **does not exist yet** and must be created in a later, explicitly approved task. Absence here is a verified API result, not an inference.

---

## 2. Scope and method

- **Region:** `us-east-1` only. Other regions were deliberately **not** enumerated; the assignment restricts the environment to `us-east-1` / `us-west-2`, and this audit is scoped to `us-east-1`.
- **Sanitisation:** the 12-digit account ID is masked as `89********67`. No access key, secret key, session token, or complete environment-variable value is reproduced anywhere in this document. Public IP addresses would have been redacted; none existed.
- **Evidence capture:** raw JSON responses were written to `/tmp/opencode/aws-b41/` (outside the repository, containing resource metadata only — no credentials) and summarised below. They are not committed.
- **IAM policy contents:** attached policy **names** were listed; policy **documents and statements were not read**, per the task's instruction not to expose sensitive policy contents.

---

## 3. Tooling setup (AWS CLI v2)

Installed and verified on 2026-12-12 before the successful audit. Local tooling only; no credentials were configured and no AWS API call was made during installation.

| Item | Value |
|---|---|
| Installation status | **Installed and verified** |
| AWS CLI version | `aws-cli/2.43.7` (Python/3.14.10, `exe/x86_64.linuxmint.22`) |
| Executable path | `~/.local/bin/aws` → `~/.local/aws-cli/v2/current/bin/aws` |
| Installation prefix | `~/.local/aws-cli` (user-local, 292 MB) |
| Administrator privileges used | **No** — `sudo` was not used |
| Credentials / profiles configured at install time | **None** — `~/.aws` did not exist |
| Network calls at install time | **None** — only local `aws --version` was executed |

**Source and authenticity.** Downloaded only from the official AWS CLI distribution host (`https://awscli.amazonaws.com/`). `apt`, PPAs, snap packages, and mirrors were deliberately not used. The download host publishes a PGP signature but no `.sha256` file, so integrity was verified with the officially documented signature method:

1. Downloaded `awscli-exe-linux-x86_64.zip` and its `.sig` file.
2. Imported the AWS CLI public key from the official install documentation into a temporary keyring (`/tmp/opencode/gnupg`, not the user's keyring).
3. Confirmed key identity: `AWS CLI Team <aws-cli@amazon.com>`, key ID `A6310ACC4672475C`, fingerprint `FB5D B77F D5C1 18B8 0511 ADA8 A631 0ACC 4672 475C`.
4. `gpg --verify` reported a good signature (exit 0). The expected "not certified with a trusted signature" warning applies because the key was imported directly.

Recorded SHA-256 of the verified package (not a secret, kept for future comparison):

```text
392c068dbe744158b8d78b799d45ce2cab314718a59c52ca87f1a023351260c7  awscli-exe-linux-x86_64.zip
```

**Install command (user-local, no sudo):**

```bash
cd /tmp/opencode/awscli-install
unzip -q awscli-exe-linux-x86_64.zip
./aws/install -i "$HOME/.local/aws-cli" -b "$HOME/.local/bin"
```

**Verification results:**

| Command | Result |
|---|---|
| `~/.local/bin/aws --version` | `aws-cli/2.43.7 Python/3.14.10 Linux/6.8.0-155-generic exe/x86_64.linuxmint.22` |
| `bash -lc 'command -v aws'` | `~/.local/bin/aws` |
| `ls -l ~/.local/bin/aws` | symlink to `~/.local/aws-cli/v2/current/bin/aws` |
| `ls -d ~/.aws` | no such directory (no credentials or config) |

A non-login shell opened before the install may not have `~/.local/bin` on `PATH`; login shells pick it up from the existing `~/.profile` block, and the absolute path always works.

---

## 4. Authentication and region

**Status: SUCCESS (verified with `sts get-caller-identity`).**

| Field | Reported value |
|---|---|
| Authentication result | **Succeeded** |
| Account | `89********67` (masked; length 12) |
| Identity kind | **assumed-role** |
| Role name | `voclabs` |
| Credential source | Process environment variables (presence confirmed only: access key, secret key, and session token are set) |
| Named profile | None (`AWS_PROFILE` unset) |

| Region item | Result |
|---|---|
| Detected / used region | `us-east-1` |
| Source of region | `AWS_REGION` and `AWS_DEFAULT_REGION` both set; region also passed explicitly on every command |
| Availability zones visible | 6 — `us-east-1a`–`1f`, all `state=available` |
| Permitted regions (assignment) | `us-east-1`, `us-west-2`; `us-east-1` is within the permitted set |

---

## 5. Inventory by service

Legend: **FOUND** = observed via API; **NOT FOUND** = empty result / configuration absent; **BLOCKED** = AccessDenied or equivalent; **NOT CHECKED** = not queried or not applicable for a documented reason.

### 5.1 Networking (VPC)

| Resource | Observed state | Status |
|---|---|---|
| VPCs | 1 total: default VPC `vpc-0f76746b95a29b4f4`, CIDR `172.31.0.0/16`, `IsDefault=true`, no tags, `state=available` | **FOUND** (default only) |
| Custom VPC | None | **NOT FOUND** |
| Subnets | 6 total, all in the default VPC, one per AZ (`us-east-1a`–`1f`), all `DefaultForAz=true`, all `MapPublicIpOnLaunch=true`, `/20` blocks inside `172.31.0.0/16`, 4091 available IPs each | **FOUND** (default only) |
| Non-default / private subnets | None. Every subnet auto-assigns public IPs; there is no private subnet | **NOT FOUND** |
| Route tables | 1 total: `rtb-0b8decff665dc5c4e`, attached to the default VPC, `Main=true` | **FOUND** (default only) |
| Routes | `172.31.0.0/16 → local` (active); `0.0.0.0/0 → igw-0614be14c41374356` (active) | **FOUND** |
| Internet Gateway | 1 total: `igw-0614be14c41374356`, attached to the default VPC | **FOUND** (default only) |
| NAT Gateway | Not queried directly; no route or subnet implies one | **NOT CHECKED** |
| Security groups | 1 total: `default` / `sg-0b5067b27eb1b95b6` in the default VPC. Ingress: all traffic from itself only. Egress: all traffic to `0.0.0.0/0`. No application or database security group exists | **FOUND** (default only) |
| VPC peering / endpoints / flow logs | Not queried (out of scope for this task) | **NOT CHECKED** |

**Interpretation:** the environment is stock-default. There is no public/private subnet split, so the proposal's two-subnet VPC does not exist and cannot be assumed.

### 5.2 Compute (EC2)

| Resource | Observed state | Status |
|---|---|---|
| EC2 instances | `Reservations` = 0; no running, stopped, or terminated instances | **NOT FOUND** |
| Instance metadata (type, AMI, profile, SGs, IPs) | Not applicable — no instance exists | **NOT CHECKED** |
| Key pairs | 1: `vockey` (RSA). Fingerprint present, not reproduced | **FOUND** |
| IAM instance profile `LabInstanceProfile` | Exists at path `/`, contains role `LabRole`, profile ID present | **FOUND** |
| IAM instance profile `EMR_EC2_DefaultRole` | Exists, contains role `EMR_EC2_DefaultRole` (pre-provisioned lab artifact, not part of this project) | **FOUND** |
| Launch templates / Auto Scaling groups | Not queried (out of scope) | **NOT CHECKED** |

### 5.3 Block storage (EBS)

| Resource | Observed state | Status |
|---|---|---|
| EBS volumes | 0 volumes in `us-east-1` | **NOT FOUND** |
| EBS snapshots (owner = self) | 0 snapshots | **NOT FOUND** |
| Volume attachments | Not applicable — no volumes | **NOT CHECKED** |
| KMS keys / encryption defaults | Not queried (out of scope) | **NOT CHECKED** |

**Interpretation:** no data volume exists yet, so the required "separate attached data volume" and the snapshot/restore validation are still to be built and evidenced later.

### 5.4 Object storage (S3)

| Resource | Observed state | Status |
|---|---|---|
| Buckets | `list-buckets` returned **0** buckets (S3 listing is account-wide, so this is not region-specific) | **NOT FOUND** |
| Per-bucket Block Public Access | Not queried — no bucket exists to query | **NOT CHECKED** (no bucket) |
| Per-bucket versioning | Not queried — no bucket exists to query | **NOT CHECKED** (no bucket) |
| Account-level public access block | `s3control get-public-access-block` → `NoSuchPublicAccessBlockConfiguration`: **no account-level public access block is configured**. This is a configuration absence, **not** an `AccessDenied` | **NOT FOUND / NOT CONFIGURED** |
| Bucket contents / objects | Deliberately out of scope; nothing to list | **NOT CHECKED** |

**Interpretation:** no storage exists, and the account-level public-access-block guardrail is not enabled. When the project bucket is created, Block Public Access must be enabled explicitly (bucket-level, and ideally account-level if lab permissions allow) plus versioning.

### 5.5 Identity and access (IAM)

| Resource | Observed state | Status |
|---|---|---|
| Caller identity | assumed role `voclabs` in account `89********67` | **FOUND** |
| IAM roles | 24 total: 10 `AWSServiceRoleFor*` service-linked roles, 4 pre-provisioned lab-generated roles (EKS/Lambda names), 4 EMR roles, `LabRole`, `myRedshiftRole`, `RedshiftRole`, `RoleForLambdaModLabRole`, `vocareum`, `vocareum-eventbridge`, `voclabs` | **FOUND** |
| `LabRole` | Exists at `/`, max session 3600 s, trust policy document present | **FOUND** |
| Managed policies attached to `LabRole` (names only) | 7 total: three lab guardrail policies (`...-VocLabPolicy1-...`, `...-VocLabPolicy2-...`, `...-VocLabPolicy3-...`), plus `AmazonSSMManagedInstanceCore`, `AmazonEKSClusterPolicy`, `AmazonEC2ContainerRegistryReadOnly`, `AmazonEKSWorkerNodePolicy` | **FOUND** (names only) |
| Inline policies on `LabRole` | 0 | **NOT FOUND** |
| Policy documents / statements | Deliberately **not read** — sensitive policy contents are out of scope | **NOT CHECKED** |
| `LabInstanceProfile` → role mapping | `LabInstanceProfile` contains `LabRole` | **FOUND** |
| Permission simulation (`simulate-principal-policy`) | Not run (would consume permissions analysis and is not needed) | **NOT CHECKED** |

**Interpretation:** the permitted lab role (`LabRole`) and its instance profile already exist, which matches the target architecture's "use `LabRole` / `LabInstanceProfile`, never embedded credentials" rule. What the guardrail policies actually allow or deny was **not** inspected, so creation-time permission behaviour is still unknown.

---

## 6. Status roll-up

| Status | Items |
|---|---|
| **FOUND** | Default VPC (1), default subnets (6), main route table + IGW route (1), Internet Gateway (1), default security group (1), availability zones (6), key pair `vockey` (1), instance profiles (2, incl. `LabInstanceProfile`), IAM roles (24, incl. `LabRole`/`voclabs`) |
| **NOT FOUND** | Custom VPC, non-default/private subnets, application or database security groups, EC2 instances (0), EBS volumes (0), EBS snapshots (0), S3 buckets (0), account-level S3 public access block (not configured), inline `LabRole` policies (0) |
| **BLOCKED / AccessDenied** | **None in this audit.** No call was rejected for permissions |
| **NOT CHECKED** | IAM policy document contents, per-bucket S3 settings (no bucket), EC2 instance metadata (no instance), NAT gateways, VPC peering/endpoints/flow logs, other AWS regions, billing/cost data |

---

## 7. Commands executed (read-only, sanitised)

Every command below was executed with `--region us-east-1 --output json` unless noted. No command outside this list touched AWS.

| # | Command | Actual result |
|---|---|---|
| 1 | `aws sts get-caller-identity` | Success; assumed role `voclabs`; account masked |
| 2 | `aws ec2 describe-vpcs` | 1 VPC (default) |
| 3 | `aws ec2 describe-subnets` | 6 subnets (all default) |
| 4 | `aws ec2 describe-route-tables` | 1 route table (main) |
| 5 | `aws ec2 describe-internet-gateways` | 1 IGW, attached |
| 6 | `aws ec2 describe-security-groups` | 1 group (`default`) |
| 7 | `aws ec2 describe-availability-zones` | 6 AZs available |
| 8 | `aws ec2 describe-instances` | 0 reservations / 0 instances |
| 9 | `aws ec2 describe-volumes` | 0 volumes |
| 10 | `aws ec2 describe-snapshots --owner-ids self` | 0 snapshots |
| 11 | `aws ec2 describe-account-attributes` | `default-vpc` = `vpc-0f76746b95a29b4f4`; `supported-platforms` = `VPC` |
| 12 | `aws s3api list-buckets` | 0 buckets |
| 13 | `aws iam list-instance-profiles` | 2 profiles (incl. `LabInstanceProfile`) |
| 14 | `aws iam list-roles` | 24 roles |
| 15 | `aws iam list-attached-role-policies --role-name LabRole` | 7 attached managed policies (names only) |
| 16 | `aws iam list-role-policies --role-name LabRole` | 0 inline policies |
| 17 | `aws iam get-instance-profile --instance-profile-name LabInstanceProfile` | Profile → `LabRole` |
| 18 | `aws ec2 describe-key-pairs` | 1 key pair (`vockey`) |
| 19 | `aws s3control get-public-access-block --account-id <masked>` | `NoSuchPublicAccessBlockConfiguration` (not configured) |
| 20 | `aws sts get-caller-identity` (repeat for evidence capture) | Same identity as #1 |

Local, non-AWS checks: `aws --version`, `command -v aws`, and presence-only checks of `AWS_*` environment variables (names printed, values never read). Masks: account ID → `89********67`; key fingerprint, `UserId`, `InstanceProfileId` intentionally omitted.

---

## 8. Learner Lab restrictions and open questions

**Observed restrictions / artefacts**

1. The session runs as assumed role `voclabs` (Vocareum-managed Learner Lab), not as a root or personal IAM user. Credentials are temporary and include a session token, so this audit is only valid for the current lab session.
2. `LabRole` carries three lab-specific guardrail managed policies (`VocLabPolicy1/2/3`). Their **contents were not inspected**, so it is unknown which services or actions they deny. No denial was encountered by the read-only calls above, but create-time permissions remain unproven.
3. The environment is untouched-default: default VPC, default security group, no instances, no volumes, no snapshots, no buckets. There is no evidence of prior deployment attempts in `us-east-1`.
4. Account-level S3 Block Public Access is **not** configured. Whether lab guardrails would override or block a future `put-public-access-block` is unknown.

**Open questions (not resolved here)**

- Does `LabRole` permit creating a VPC with public/private subnets, an Internet Gateway, and route tables?
- Which EC2 instance types are permitted in this lab, and is there a vCPU quota that limits the planned instance?
- Will the lab's guardrail policies allow `s3:PutBucketPublicAccessBlock` / `s3:PutBucketVersioning` on a new bucket, and at account level?
- Do lab resources survive after the lab session ends (Learner Lab resets), or must the whole stack be rebuilt per session?
- Is `vockey` the intended key pair for SSH access, or will SSM Session Manager (`AmazonSSMManagedInstanceCore` is attached) be the access path instead?
- Are there SCPs or organization-level restrictions beyond the role's managed policies?

---

## 9. Resources that may be required later (not created)

Listed for planning only. **None was created, and nothing here authorises creation.** Creation belongs to a later, explicitly approved task and is described in [`aws-deployment-runbook.md`](./aws-deployment-runbook.md).

| # | Resource | Why it is needed | Current state |
|---|---|---|---|
| 1 | Custom VPC (e.g. `10.0.0.0/16`) with name tags | Proposal requires an isolated network, not the default VPC | Does not exist |
| 2 | Public subnet (one AZ) | Hosts the EC2 instance / Compose stack | Does not exist |
| 3 | Private subnet (same or second AZ, no IGW route) | Required VPC layout per architecture | Does not exist |
| 4 | Internet Gateway + public route table (`0.0.0.0/0`) | Inbound HTTP/HTTPS reachability | Does not exist |
| 5 | Private route table without a default route (no NAT Gateway) | Enforces the no-NAT baseline | Does not exist |
| 6 | Application security group (22 or SSM, 80/443 inbound) | Least-privilege instance access | Does not exist (only `default` SG) |
| 7 | Database security group allowing `5432` **only** from the app SG | Keeps PostgreSQL off the public path | Does not exist |
| 8 | EC2 instance (Linux, Docker + Compose) in the public subnet, using `LabInstanceProfile` | Runs Flask + PostgreSQL | Does not exist |
| 9 | Separate EBS data volume (e.g. `gp3`) in the instance's AZ, formatted and mounted for PostgreSQL | Persistence requirement (R4) | Does not exist |
| 10 | EBS snapshot of that data volume + restore test | Snapshot/restore validation (R4) | Does not exist |
| 11 | Private S3 bucket (globally unique name) with Block Public Access + versioning | Study-document storage (R5) | Does not exist |
| 12 | Attachment metadata table/columns in PostgreSQL | Links documents to tasks | Not verified; app-level work not started |
| 13 | No new IAM role required | `LabRole` / `LabInstanceProfile` already exist and are the permitted path | Exists |

**Deliberately excluded:** NAT Gateway (baseline forbids it), authentication/payments/notifications/AI services (out of MVP scope), and any resource in a region other than the approved one.

---

## 10. Read-only compliance

- All AWS operations were `describe-*`, `list-*`, or safe `get-*` calls. **Zero** create/update/delete/start/stop/attach/detach/lifecycle calls were issued. No IAM write operations and no permission-denied mutation tests were performed.
- No command could incur cost; `describe`/`list`/`get` calls are free of charge.
- No credentials, session tokens, secrets, or full environment-variable values were printed, stored in the repository, or written to project documentation. Credential files were not created.
- Raw API responses live only in `/tmp/opencode/aws-b41/` (temporary, outside the repo, metadata only) and may be deleted safely.
- No application source, Dockerfile, Compose file, infrastructure, or deployment configuration was modified.

---

## 11. Audit history

| Date | Event | Outcome |
|---|---|---|
| 2026-12-12 | First audit attempt | **Blocked locally** before the AWS API boundary: no AWS CLI and no credential provider. Zero AWS calls; every resource category was `NOT CHECKED`, not "absent". |
| 2026-12-12 | AWS CLI v2 installed and verified (§3) | CLI available at `~/.local/bin/aws`; still no credentials or region. |
| 2026-12-12 | Audit re-run with a lab session | **Success.** Sections 1–10 record the verified inventory; the lab was clean and default-only. |

**Do not treat this document as a deployment record.** It records a clean, mostly empty lab environment, not an approved or deployed architecture.
