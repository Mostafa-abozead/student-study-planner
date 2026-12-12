# Test Plan and Results

This is the single status matrix for the CSE363 requirements (R1–R8), the assignment tests (T1–T8), the required network-path tests, and the research measurement. It records what is actually verified, what is implemented but untested, what is planned, and what is blocked. It does not replace raw evidence; it links to it.

**Last reviewed:** 2026-12-12
**Status legend:**

| Status | Meaning |
|---|---|
| **Verified** | Actually observed, with saved output/screenshot |
| **Implemented, not tested** | Code/config exists, but the required check has not been run |
| **Planned** | Designed only; no evidence |
| **Blocked** | Cannot proceed in the current environment |
| **Requires approval** | Needs an explicit operator/instructor decision first |

**Authoritative sources:** [`docs/project-specification.pdf`](../project-specification.pdf) for requirements, [`aws-environment-audit.md`](./aws/aws-environment-audit.md) for the verified AWS baseline, and [`aws-deployment-runbook.md`](./aws/aws-deployment-runbook.md) for the deployment procedure. The proposal and architecture diagram are **proposed designs**, not deployment evidence.

---

## 1. Requirement matrix (R1–R8)

| ID | What must be demonstrated | Status | Evidence / location | Remaining action |
|---|---|---|---|---|
| **R1** EC2 | ≥1 Linux EC2 instance; documented AMI, type, region/AZ; reachable application; bootstrap steps; minimal inbound ports | **Planned** | Runbook §3.3, §7 | Create the instance after approval; capture `describe-instances`, public IPv4, `/health`, bootstrap log |
| **R2** VPC | Custom VPC with public/private subnets, route tables, IGW, SGs; private subnet has no IGW route; no NAT; DB isolated at two levels; ≥1 allowed and ≥2 blocked paths | **Planned** | Runbook §1, §3.2, §4 (T6) | Create the network; capture `describe-vpcs/subnets/route-tables/internet-gateways/security-groups`; run the path tests |
| **R3** IAM | Permission matrix; least privilege / instance role; allowed and denied action; no committed credentials | **Partially verified; Requires approval** | Audit §5.5 (`LabRole`/`LabInstanceProfile` exist, 7 managed policies, 0 inline); runbook §3.6 | Decide the denied-test method (decision 8); capture on-instance identity and allowed/denied results; write the permission matrix |
| **R4** EBS | Separate attached data volume in the same AZ; formatted/mounted; persistent container data; survives recreation and stop/start; snapshot + restore | **Planned** | Runbook §3.4, §3.7 | Create/attach/mount the volume; run persistence and snapshot/restore tests |
| **R5** S3 | Defined use case; upload/retrieve; versioning + prior-version recovery; controlled access; Block Public Access | **Planned; app integration Not implemented** | Runbook §3.5 | Create the bucket and run version tests; decide CLI workflow vs in-app attachments (decision 6) |
| **R6** Docker | Student-authored Dockerfile and `.dockerignore`; ≥2 cooperating Compose services; networking, env vars, persistence, restart policy, health checks; build/start/logs/troubleshoot/recreate; two quality improvements with one measured comparison | **Partially verified locally; EC2 half Planned** | [`Dockerfile`](../../Dockerfile), [`.dockerignore`](../../.dockerignore), [`compose.yaml`](../../compose.yaml), [`B3.1`](./B3.1-docker-postgres-integration.md) | Document the two quality improvements and one measured comparison; repeat on EC2 |
| **R7** AWS CLI | ≥3 meaningful operations across ≥2 services; ≥1 reusable script with inputs/error handling; no embedded credentials | **Planned** (read-only audit commands exist; no script) | Audit §7; runbook §3, §5 | Add `scripts/aws/` with preflight/deploy/evidence/cleanup and safe errors; capture a dry-run and a real query |
| **R8** Ops/cost | Status/metrics/logs; failure scenario + recovery; cost table and hidden charges; cleanup checklist | **Partially verified locally; cloud Planned** | B3.1 health/logs; runbook §3.8, §6, §7 | Demonstrate container failure/recovery; build the cost-assumption table; execute and record cleanup |

**Not complete merely because a plan or diagram describes it.** R1–R5, R7, and the cloud half of R8 have no AWS evidence yet.

---

## 2. Assignment tests (T1–T8)

| ID | Test | Steps | Expected result | Actual result | Status | Evidence |
|---|---|---|---|---|---|---|
| **T1** | Reachability | Confirm the instance public IPv4; open `http://<public-ip>/health`; create a task | Public IPv4 present; HTTP 200 `{"status":"ok",...}`; task visible | Not run on EC2 | **Planned** | — |
| **T2** | Container cooperation | `docker compose ps`, logs, `/health` | `web` and `db` up/healthy; DB-backed health and queries work | Both healthy; `/health` 200; create/retrieve/update worked | **Verified locally** | [B3.1](./B3.1-docker-postgres-integration.md), [`compose-health.txt`](./evidence/b3.1/compose-health.txt) |
| **T3** | Persistence | Recreate web; `down`/`up`; EC2 stop/start | Task survives each step | Survived web recreation and `down`/`up` locally; EC2 stop/start not run | **Verified locally; EC2 Planned** | [`persistence-after-recreate.txt`](./evidence/b3.1/persistence-after-recreate.txt), [`web-recreation.txt`](./evidence/b3.1/web-recreation.txt) |
| **T4** | Storage protection | List S3 versions; open a presigned URL | Prior version retrievable; URL works only within expiry | Not run — no bucket | **Planned** | — |
| **T5** | Recovery | EBS snapshot → new volume → verify a record (or approved fallback) | Data present in the restored volume, or a documented blocker | Not run — no volume | **Planned** | — |
| **T6** | Security | Allowed: browser→80, web→db. Blocked: external 5432, SSH outside the approved CIDR. IAM allowed/denied | 1 allowed pass, 2 blocked passes, denial captured | Local: DB port unpublished (`5432/tcp` not on host). EC2/SG/IAM not run | **Partially verified; Requires approval** | [`compose-health.txt`](./evidence/b3.1/compose-health.txt); audit §5 |
| **T7** | Automation | Run the CLI script with `--help`/dry-run and one evidence query | Verifiable output, safe errors | No script exists | **Planned** | — |
| **T8** | Operational failure | Stop/kill the web container; diagnose with `ps`/logs; restart | Service restored, cause explained | Not run on EC2 (local recovery not recorded as a failure test) | **Planned** | — |

**No planned test is marked passed.** The only verified results are the local B3.1 checks above.

---

## 3. Network-path tests (R2)

| Path | Expected | Status | Evidence |
|---|---|---|---|
| Browser → EC2 port 80 | Allowed from the approved source | **Planned** | — |
| `web` → `db:5432` inside Compose | Allowed | **Verified locally** | B3.1 create/retrieve queries |
| External host → EC2 port 5432 | Blocked (no SG rule; port unpublished) | **Verified locally at the container level; EC2 Planned** | [`compose-health.txt`](./evidence/b3.1/compose-health.txt) |
| SSH from outside the approved CIDR | Blocked | **Planned** | — |
| Private subnet → Internet | Blocked (no IGW route, no NAT) | **Planned** | — |

At least one allowed and two blocked paths must be demonstrated on AWS for R2.

---

## 4. Research measurement

The assignment requires at least three design decisions, each with at least two feasible alternatives, reliable sources, evidence classification, and at least one real measurement.

| Item | Status | Note |
|---|---|---|
| Three decisions with alternatives and sources | **Not started** | Candidate decisions: EBS vs S3 for PostgreSQL; single EC2 vs managed database; CLI vs in-app S3 workflow |
| One real measurement | **Planned** | Candidate: image-size or response-time comparison for the two Docker quality improvements; the proposal's costs are estimates, not measurements |
| Evidence classification | **Planned** | Use the same `Verified / Planned / Unverified` labels as this document |

---

## 5. Milestone B and Milestone C deliverables

### Milestone B

| Deliverable | Status | Evidence |
|---|---|---|
| Working local multi-container system | **Verified** | [`compose.yaml`](../../compose.yaml), [`Dockerfile`](../../Dockerfile), [B3.1](./B3.1-docker-postgres-integration.md) |
| Dockerfile + Compose file | **Verified** | Repository files; local build/start recorded in B3.1 |
| Local vertical slice (create → store → retrieve → update → recreate) | **Verified** | [B3.1](./B3.1-docker-postgres-integration.md) and evidence directory |
| EC2/VPC setup evidence | **Planned — not started** | Audit proves the resources are **absent**; the lab is available but no deployment has been run |
| Access restrictions and risks | **Partially documented** | Runbook §7; local DB isolation verified, AWS controls planned |

### Milestone C (not started)

| Deliverable | Status |
|---|---|
| Deployed EC2/VPC/EBS/S3 with evidence | **Not started** |
| Reusable AWS CLI scripts | **Not started** (`scripts/aws/` absent) |
| Snapshot/restore and S3 prior-version evidence | **Not started** |
| Consolidated cost analysis | **Planned** (proposal estimate only) |
| Executed cleanup record | **Not started** |
| 5–10 page technical report | **Not started** — deliberately not created before evidence exists |
| Contribution log | **Not started** (promised in the proposal) |
| AI-assistance declaration | **Not started** |

A technical report is intentionally **not** included in the repository yet: writing it now would require inventing results.

---

## 6. Evidence index

All links below resolve to real files. The raw evidence is preserved unchanged.

| Evidence | What it shows |
|---|---|
| [B3.1 integration report](./B3.1-docker-postgres-integration.md) | Full local Docker/PostgreSQL vertical slice |
| [Compose health output](./evidence/b3.1/compose-health.txt) / [screenshot](./evidence/b3.1/compose-health.png) | Both services healthy; DB port unpublished |
| [Dashboard screenshot](./evidence/b3.1/dashboard.png) | Filtered task dashboard |
| [Create request](./evidence/b3.1/create-task.txt) | POST and redirect |
| [Retrieve + DB row](./evidence/b3.1/retrieve-created-task.txt) | Stored values match |
| [Created task screenshot](./evidence/b3.1/task-created-retrieved.png) | Created/retrieved record |
| [Update + DB row](./evidence/b3.1/update-task.txt) / [screenshot](./evidence/b3.1/task-updated.png) | Updated values |
| [Web recreation](./evidence/b3.1/web-recreation.txt) | Web container replaced, DB unchanged |
| [Persistence checks](./evidence/b3.1/persistence-after-recreate.txt) / [screenshot](./evidence/b3.1/task-after-web-recreation.png) | Task survives recreation |
| [Temporary record retrieval](./evidence/b3.1/task-created-retrieved.txt) | Second screenshot record |
| [Temporary record cleanup](./evidence/b3.1/screenshot-task-cleanup.txt) | Test record removed |
| [Cleanup and logs](./evidence/b3.1/cleanup-and-logs.txt) | Test rows removed; sanitized service logs |
| [AWS environment audit](./aws/aws-environment-audit.md) | Verified AWS baseline (default VPC only; no workloads) |
| [AWS deployment runbook](./aws/aws-deployment-runbook.md) | Planned deployment procedure and approval gates |

**No AWS deployment evidence exists yet.** Do not add `evidence/b4.x/` until a real, approved deployment produces it.
