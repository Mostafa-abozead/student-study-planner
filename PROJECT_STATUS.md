# Student Study Planner — Project Status

**Status date:** 2026-12-17

**Current phase:** Milestone C — final documentation package prepared and awaiting owner review

**Current task:** Final documentation reconciliation completed in the working tree (report, test records, architecture diagram, research decisions, cost/cleanup docs, README, evidence index, submission checklist). Nothing was committed, pushed, deployed, or modified in AWS; existing evidence images and the accepted Milestone B package are unchanged.

**Next task:** Owner must review/accept the documentation changes, fill team contribution and AI-assistance placeholders, refresh cost prices in the current AWS Pricing Calculator, decide whether to capture remaining evidence gaps, and only then package/commit/push with approval.

## Milestone status

| Milestone | Status | Notes |
|---|---|---|
| Milestone A | Archived | Historical records are preserved under `docs/archive/` and are not current-state evidence. |
| Milestone B | **CLOSED — accepted by owner** | Preserved under `submission/milestone-b/`; immutable. |
| Milestone C | **IN PROGRESS — documentation complete, verification gaps remain** | Final report/diagram/evidence index/research/cost/cleanup/checklist created. R1–R8 and T1–T8 retain honest partial statuses; missing captures and owner placeholders are listed below. |

Milestone B is closed and immutable. Do not rebuild, replace, or refactor working application or AWS components. New Milestone C evidence and documentation belong under `submission/milestone-c/`.

## Verified repository state (updated 2026-12-17)

This section records repository inspection and local command results; it does not independently verify runtime/AWS acceptance.

- **Git/evidence tracking:** HEAD remains `4238bee`. The 18 R6/R8 PNGs previously noted as untracked are tracked at HEAD and confirmed by the supplied QA review; existing evidence images are unchanged. The working tree now contains the new/updated documentation files from this pass; nothing was staged/committed/pushed.
- **Local test check actually run on 2026-12-17:** `source .venv/bin/activate && python -m pytest -q` → **92 passed in 2.41s**. Tests use in-memory SQLite and a fake S3 client; this is not PostgreSQL/S3 or AWS integration evidence.
- **Application implementation verified by inspection:**
  - Flask/Jinja2 task CRUD/filter/status-delete workflows; server-side validation; `/health` checks database and `tasks` table; no application authentication.
  - S3 attachments in `app/storage.py`, `TaskAttachment` in `app/models.py`, upload/download routes in `app/routes.py`; fixed extension/declared-MIME allowlist; default 5 MB configurable max; stable key `tasks/<task_id>/attachment`; presigned GET redirect default 300 s (max 604800 s); boto3 default credential chain; no S3 delete calls; optional S3 config.
  - `Dockerfile` (`python:3.12-slim`, requirements-first caching, non-root `app`, Gunicorn 2 workers), `.dockerignore`, `compose.yaml` (web+db, health checks, restart policy, unpublished 5432, named volume), `compose.ec2.yaml` (EBS bind mount via `EBS_DATA_DIR`, host port 80 override).
  - `scripts/aws/inspect-resources.sh`: tracked executable `100755`, read-only EC2/EBS/S3 operations, default credential chain, help/validation/error handling.
- **Evidence baseline:** R1–R8 folders contain captured PNGs, fixtures, `MC-R6-01-docker-build-measurement.txt`, C2.2 design note, and C1.1 blocker record. All 18 R6/R8 PNGs are tracked/reviewed; `MC-R3-02` duplicates `MC-R3-01`, `MC-R3-03` is mislabeled, and `MC-R6-08`/`09`/`10` largely overlap.
- **Local AWS credentials:** unavailable during C1.1 (`NoCredentials`, exit 253); no independent live AWS revalidation was performed in this documentation pass.

## As-built architecture and data flows

- One EC2 instance `i-07cebb64a1b4a26b3` (`t3.small`, `us-east-1a`, running) in public subnet `10.20.1.0/24` of custom VPC `10.20.0.0/16`; public route `0.0.0.0/0` → IGW `igw-003ea406b77452827`; private subnet `10.20.2.0/24` has local-only route and **no workload** (conceptual internal-tier placement, no NAT Gateway).
- Security Group `sg-0c87bae3546ee0684`: HTTP 80 from `0.0.0.0/0`, SSH 22 from restricted sources, no 5432 ingress. PostgreSQL also has no published host port; `web` reaches `db:5432` on Compose network `student-study-planner_default`.
- `LabInstanceProfile`/`LabRole` attached; seven attached policies shown, 3 customer-managed VocLab policies; no static keys in app. Exact policy actions/denial not captured.
- Separate 20 GiB gp3 EBS data volume `vol-026424a47d8678b69` attached/mounted at `/mnt/study-data`, bind-mounted to `/var/lib/postgresql/data`; snapshot `snap-055ff8d0859a2e24e` completed; restored 20 GiB volume `vol-09af7c0a174d357f0` attached; restore-test DB row `EBS-PERSISTENCE-TEST` present. Inventory also shows 8 GiB root volume and 20 GiB restore-test volume (48 GiB gp3 total).
- Private S3 bucket (`us-east-1`), versioning enabled, Block Public Access all on, no bucket policy shown; two versions of `tasks/1/attachment` (124 B current, 90 B previous) demonstrated. Attachments use role-authorized boto3 PutObject/GetObject and presigned GET redirect.
- Public IPv4 is dynamic after stop/start (captures show `3.238.89.157` and `3.218.143.114`); no Elastic IP is evidenced.
- See [`submission/milestone-c/final/Milestone-C-Architecture.png`](submission/milestone-c/final/Milestone-C-Architecture.png) and [report](submission/milestone-c/report/Milestone-C-Report.md).

## R1–R8 status (honest)

| Requirement | Current status | Existing evidence supports | Missing / next action |
|---|---|---|---|
| R1 — EC2 | **Partial** | Instance details/status, role, public `/health`; `MC-R1-04` captures the AMI ID; public workflow procedure prepared in `MC-R1-05` | Run T1 against current public endpoint; captured bootstrap transcript if required |
| R2 — VPC/network | **Partial** | VPC, subnets, route tables, IGW, SG rules/no 5432; allowed public/internal paths; exact external probes prepared in `MC-R2-05/06` | Run TCP/5432 and unauthorized-SSH probes from verified external source |
| R3 — IAM | **Partial; restricted-action simulation captured** | `MC-R3-04` shows STS caller identity; `MC-R3-05` shows `iam:CreateUser` `ImplicitDeny` in policy simulator; lab restriction prevents actual mutation | Exact policy/trust statements remain unavailable; simulator is not an actual denied API response; instructor acceptance may be required |
| R4 — EBS | **Partial** | Attached data volume, bind mount, snapshot/restore screenshots and row; mapping gap documented in `MC-R4-06`; stop/start procedure prepared in `MC-R4-07` | Prove restored volume-to-NVMe/mount/container/database row chain; stop/start requires owner approval and remains NOT TESTED |
| R5 — S3 | **Captured/reviewed; satisfied evidence** | Bucket, versioning, BPA all on, v1/v2 upload/download, two versions preserved, role-authorized access; implementation inspected | Optional direct unsigned object denial and explicit presigned-URL capture; live re-run |
| R6 — Docker | **Isolated deployment verified; production deployment not re-run** | `MC-R6-11` records isolated Compose build/start, health, task workflow, DB-container recreation, logs, and retained named volume | Test used a temporary copy of selected repository files, not a fresh clone or EC2 deployment; image-size comparison optional; existing `MC-R6-08`–`10` overlap |
| R7 — AWS CLI | **Captured/reviewed; satisfied evidence** | Executable read-only script with help/validation/error handling; EC2/EBS/S3 outputs; CLI vs console discussion in report | Independent live re-run (not performed) |
| R8 — Operations | **Partial** | `MC-R8-10` records isolated diagnosed DB failure and recovery; public pricing sources reviewed and estimate updated; cleanup checklist classified non-destructively | Cleanup remains NOT TESTED; no Pricing Calculator export or account charges; live AWS operational state unavailable |

## T1–T8 status

Full records: [`submission/milestone-c/report/T1-T8-test-records.md`](submission/milestone-c/report/T1-T8-test-records.md).

| Test | Status | Basis / gap |
|---|---|---|
| T1 Reachability | **Partial — not PASS; prepared procedure NOT TESTED** | Public `/health` and attachment workflow captured; `MC-R1-05` owner procedure needs current endpoint |
| T2 Container cooperation | **PASS (captured; not independently re-run)** | `MC-R6-02/03/05/06` show services/network/logs/non-root/health |
| T3 Persistence | **PASS for container recreation** | `MC-R6-07` row survives DB recreation; `MC-R6-04` bind mount; EC2 stop/start not tested |
| T4 Storage protection | **PASS (captured; optional direct-denial/presign capture absent)** | `MC-R5-02/03/05/06/07` versioning/BPA/upload/download/two versions |
| T5 Recovery | **PASS with linkage limitation; mapping INCONCLUSIVE** | Snapshot/restored volume/mount/row captured, but full restored-volume-to-row chain is not proven; `MC-R4-06` documents gap |
| T6 Security | **Partial — NOT PASS** | IAM STS identity and restricted-action simulator captured; external blocked 5432/SSH probes in `MC-R2-05/06` are NOT TESTED |
| T7 Automation | **PASS (captured; not independently re-run)** | `MC-R7-01..04` outputs + executable script inspected |
| T8 Operational failure | **PASS for isolated local stack; production NOT TESTED** | `MC-R8-10` records health failure, diagnosis logs, recovery, and task persistence; production not touched |

## Evidence closure work added

- Added NOT TESTED owner records for public T1 and external R2 probes; inconclusive R4 volume mapping and NOT TESTED stop/start procedure.
- Added actual isolated local R6 deployment and R8 failure/recovery records, plus non-destructive cleanup checklist validation.
- Updated the IAM matrix with STS and policy-simulation captures, and updated the cost estimate with verified public pricing sources while retaining S3/calculator/account-billing limitations.

## Deliverables created in this pass

- [`README.md`](README.md) — reconciled with local setup, AWS deployment, configuration, routes, tests, troubleshooting, teardown, links.
- [`submission/milestone-c/evidence-index.md`](submission/milestone-c/evidence-index.md) — reconciled with tracked/reviewed statuses, links, categories, gaps.
- [`submission/milestone-c/report/Milestone-C-Report.md`](submission/milestone-c/report/Milestone-C-Report.md) and [rendered PDF](submission/milestone-c/report/Milestone-C-Report.pdf) — final technical report (cover, sections 1–6, references, appendices); PDF 13 A4 pages total with 9-page main body.
- [`submission/milestone-c/report/T1-T8-test-records.md`](submission/milestone-c/report/T1-T8-test-records.md) — detailed T1–T8 records with evidence links/outcomes.
- [`submission/milestone-c/final/Milestone-C-Architecture.png`](submission/milestone-c/final/Milestone-C-Architecture.png) and [`.dot`](submission/milestone-c/final/Milestone-C-Architecture.dot) — as-built architecture, private subnet marked conceptual/no workload, undeployed services marked not deployed.
- [`submission/milestone-c/final/SUBMISSION-CHECKLIST.md`](submission/milestone-c/final/SUBMISSION-CHECKLIST.md) — final checklist with links and owner-required items.
- [`submission/milestone-c/research/decision-01-compute-choice.md`](submission/milestone-c/research/decision-01-compute-choice.md), [decision-02-storage-choice.md](submission/milestone-c/research/decision-02-storage-choice.md), [decision-03-build-design.md](submission/milestone-c/research/decision-03-build-design.md), [measurement-summary.md](submission/milestone-c/research/measurement-summary.md).
- [`submission/milestone-c/evidence/03-r3-iam/MC-R3-06-permission-matrix.md`](submission/milestone-c/evidence/03-r3-iam/MC-R3-06-permission-matrix.md) — documented required vs observed IAM matrix.
- [`submission/milestone-c/evidence/08-r8-operations/MC-R8-11-cost-estimate.md`](submission/milestone-c/evidence/08-r8-operations/MC-R8-11-cost-estimate.md) — public T3/EBS/IPv4 rates checked; S3 and configuration-specific calculator estimate remain open.
- [`submission/milestone-c/evidence/08-r8-operations/MC-R8-12-cleanup-checklist.md`](submission/milestone-c/evidence/08-r8-operations/MC-R8-12-cleanup-checklist.md) — **NOT TESTED**; destructive actions require approval.
- New closure records: `MC-R1-05`, `MC-R2-05/06`, `MC-R4-06/07`, `MC-R6-11`, `MC-R8-10`, and `MC-R8-13` under the corresponding evidence folders.
- `AGENTS.md` left unchanged (existing statements remain accurate).

## Still pending / owner actions

1. Review and accept all new documentation; fill final six-member roster/contributions/dates/commits/evidence and complete the AI-assistance declaration (placeholders in report!).
2. Run T1 with the current public endpoint; run R2 probes from an external unauthorized source; obtain R4 volume mapping from the authorized instance and perform stop/start only with explicit approval.
3. If permitted by the lab, capture exact IAM policy/trust details read-only and seek instructor confirmation that the `ImplicitDeny` simulation satisfies the restricted-action requirement.
4. Generate a configuration-specific Pricing Calculator estimate (S3 rate remains a planning assumption); perform any cleanup only with explicit approval after demonstration.
5. Optionally regenerate the report PDF/final ZIP after documentation review; verify report page count (target 5–10 pages excluding cover/references/appendices).
6. Commit/push only with explicit approval. No files were staged/committed/pushed; no AWS resources were modified.

## History

- C0.1–C0.2: workspace and initial requirement tracking created.
- C1.1: local read-only AWS inventory blocked by `NoCredentials`; blocker record saved.
- C2.1–C2.2: S3 integration reconnaissance and attachment design documented.
- Later work: S3 attachments implemented with tests; R1–R7 evidence screenshots captured; `scripts/aws/inspect-resources.sh` added; `MC-R6-01-docker-build-measurement.txt` added.
- 2026-12-16: tracking reconciliation; R6/R8 PNGs later confirmed tracked at HEAD `4238bee`.
- 2026-12-17: final documentation phase completed locally: reconciled README/status/evidence index; created report, T1–T8 records, architecture diagram, research decisions/measurement summary, permission matrix, cost estimate, untested cleanup checklist, and submission checklist. Existing evidence images, Milestone B package, and archive untouched; no AWS actions; no commit/push.
- 2026-12-17: Stage 1 closure attempt recorded owner-dependent T1/R2/R4 tests as NOT TESTED/INCONCLUSIVE; verified isolated local Compose deployment and DB failure/recovery; reviewed public AWS pricing sources; documented cleanup checklist classifications without execution. Stage 1 remains incomplete.
