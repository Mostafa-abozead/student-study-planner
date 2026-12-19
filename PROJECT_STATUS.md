# Student Study Planner — Project Status

**Status date:** 2026-12-19

**Current phase:** Milestone C — on 2026-12-18, the owner confirmed that all six members reviewed and approved the roster/shared-contribution summary, confirmed live-demonstration participation, and acknowledged team responsibility for submitted work and AI-assisted content. Shared focus areas remain organizational labels, not exclusive ownership claims or invented daily task records. PR #1 was merged into `main`, and the report PDF was regenerated from the current Markdown by GitHub Actions. **Submission readiness: READY FOR SUBMISSION**, provided the rubric does not separately require per-member AI-use attribution/OpenCode model details or tested-cleanup evidence. Cleanup remains approval-gated and NOT TESTED in attached records.

**Owner confirmation (recorded 2026-12-17):** The project owner explicitly confirmed that all AWS-related tests and operations required for the project have already been successfully performed and does not want them repeated. Verification basis recorded for those items: **"Owner-confirmed successful execution; not independently re-executed during documentation closure."** The confirmation does not fabricate missing outputs, establish destructive cleanup execution, or constitute written instructor acceptance/waiver.

**Authoritative entry points:** [README](README.md), [final report Markdown](submission/milestone-c/report/Milestone-C-Report.md) / [PDF](submission/milestone-c/report/Milestone-C-Report.pdf), [evidence index](submission/milestone-c/evidence-index.md), [T1–T8 test records](submission/milestone-c/report/T1-T8-test-records.md), and [submission checklist](submission/milestone-c/final/SUBMISSION-CHECKLIST.md).

## Current bonus-branch deployment (2026-12-19)

- **Branch:** `bonus/ai-agent-mcp` (the deployment with student accounts and the Gemini/MCP website assistant; do not confuse this with the historical Milestone C `main`-branch baseline below).
- **Current public hostname:** `studyplanner-ai.duckdns.org` — [application](https://studyplanner-ai.duckdns.org/tasks), [AI Assistant](https://studyplanner-ai.duckdns.org/assistant), [health check](https://studyplanner-ai.duckdns.org/health), [remote MCP](https://studyplanner-ai.duckdns.org/mcp). The last confirmed IPv4 target is `50.19.125.251`; Elastic IP association is not verified.
- The address was confirmed by the owner after the server move, but Elastic IP association has **not** been verified. Re-check the EC2 console before relying on it after a stop/start.
- The owner reported the site reachable and the health endpoint healthy; the Gemini/MCP website assistant was confirmed working after the Gemini tool-response compatibility fix. This documentation review did not re-run AWS, Docker, application, or destructive operations.
- On 2026-12-19, HTTPS login (200), HTTP-to-HTTPS redirect (308), Secure session-cookie attributes, and invalid MCP bearer-token rejection (401) were verified from owner-provided output. External Codex and Claude both successfully exercised `list_tasks`, `create_task`, and `update_task` against the same HTTPS MCP endpoint on 2026-12-19. Claude's create/update test used task ID 5; the updated status and priority were confirmed by listing tasks again. The current bonus deployment architecture is documented in `docs/BONUS-MCP-ARCHITECTURE.md`.
- Historical addresses and architecture captures below remain point-in-time evidence for earlier deployments; they are not current endpoint references.

## Bonus AI Agent + MCP completion track (2026-12-19)

This bonus checklist is separate from the historical Milestone C status above. The
Milestone C submission-ready statement does not mean every bonus-specific test or demo
item has been completed.

- **Shared task service:** `app/task_service.py` centralizes user-scoped task listing,
  creation, update, and validation. The Flask task create/edit/status routes and the
  three MCP tools use this service; MCP tools no longer query or mutate task ORM records
  directly.
- **MCP audit logging:** tool logs record tool name, authenticated caller ID, success or
  failure, and failure type. They do not include bearer tokens, prompts, task content,
  or credentials.
- **Agent safety:** the Gemini agent is instructed to treat task fields and tool results
  as untrusted data, ignore embedded instructions, protect secrets, and confirm writes
  only from successful tool responses.
- **Regression tests:** `tests/test_task_service.py` covers user-scoped listing,
  due-date ordering, invalid limits, create/update validation, and ownership isolation.
  The latest branch head still requires a completed green CI run; the earlier green
  workflow for the initial service-layer commit does not verify later commits. The
  full suite passed **135 tests in 11.24s** on code commit
  `bbffa89833b279d2c6b1b346a9ea517eb6e90083`. Subsequent commits changed only
  documentation; CI for the latest documentation head is still running.
- **External MCP clients:** Codex CLI and Claude custom connector previously completed
  list/create/update operations against the same HTTPS MCP endpoint. README documents
  their setup and tool schemas. Invalid bearer-token HTTP 401 was verified from the
  deployed endpoint. Missing-token rejection is covered by `tests/test_mcp_auth.py`;
  a separate live missing-token HTTP check has not been captured.
- **Agent multi-step evidence:** the agent discovers tools dynamically and supports
  multiple tool-call rounds. A single website-assistant prompt demonstrating chained
  operations has not yet been captured.
- **Demo:** intentionally postponed until code, tests, documentation, and final review
  are complete.

These branch edits did not deploy code to EC2, restart containers, migrate the database,
or change live task records.

## Remaining owner inputs and approval actions

1. **Team contribution log:** `submission/milestone-c/CONTRIBUTIONS.md` records the shared collaboration period (10–18 December 2026) and six collaborative focus areas. The owner confirmed on 2026-12-18 that all six members reviewed and approved the names/spellings and shared-work description and confirmed live-demo participation. Individual daily tasks, commit authorship, and per-person evidence are not invented.
2. **Report PDF synchronization:** completed after PR #1 was merged. GitHub Actions regenerated `submission/milestone-c/report/Milestone-C-Report.pdf` from the current Markdown on 2026-12-18; the 12-page A4 output passed `pdfinfo`, text extraction, Appendix B/C presence, and readiness-string checks. The PDF was committed to `main` in `41a4895a93213ce128c92e8a4c15a4028f2ce5a3`.
3. **Appendix C — AI-assistance declaration:** the owner confirmed on 2026-12-18 that the team reviewed the declaration and acknowledged responsibility for all submitted and AI-assisted work. Per-member AI usage and OpenCode model/version were not recorded; add only if the course explicitly requires them.
4. **Cleanup execution status (conditional):** cleanup remains an approval-gated plan, **NOT TESTED in attached records**. Do not claim completion. If the course requires tested-cleanup evidence, obtain authorization, execute after demonstration/evidence preservation, and record date/operator/action/result in a new record without overwriting `MC-R8-12`.
5. **Git review and merge:** PR [#1](https://github.com/Mostafa-abozead/student-study-planner/pull/1) was merged into `main` on 2026-12-18 (merge commit `2d66cd32ac8e1e00fe6fc19e39d0ca60ed69551e`). The PDF regeneration commit is `41a4895a93213ce128c92e8a4c15a4028f2ce5a3`. No AWS resources or application code were changed by these documentation updates.
6. **No repeat tests requested:** existing AWS execution confirmation and captured evidence are retained. Missing transcripts/optional evidence attachments are documented limitations, not a reason to rerun AWS/Docker tests solely for this documentation update.

## Verified repository baseline (main branch, 2026-12-17 snapshot)

The following inventory describes the previously reviewed `main`-branch baseline, not the current contribution-update branch.

- **Git state:** branch `main`, HEAD `f07b9c966311bc323fbb7a8f0f5672052c2767fa` (`final`), matching `origin/main`. Working tree has **18 modified** files and **13 deleted** 0-byte `.gitkeep` placeholders; **0 staged**, **0 untracked**. Nothing committed or pushed.
  - Modified files: `.dockerignore`, `PROJECT_STATUS.md`, `README.md`, `submission/milestone-c/evidence-index.md`, `submission/milestone-c/evidence/03-r3-iam/MC-R3-06-permission-matrix.md`, `submission/milestone-c/evidence/08-r8-operations/MC-R8-11-cost-estimate.md`, `MC-R8-12-cleanup-checklist.md`, `MC-R8-13-cleanup-checklist-validation.md`, `submission/milestone-c/final/Milestone-C-Architecture.dot`, `Milestone-C-Architecture.png`, `SUBMISSION-CHECKLIST.md`, `submission/milestone-c/report/Milestone-C-Report.md`, `Milestone-C-Report.pdf`, `T1-T8-test-records.md`, and `submission/milestone-c/research/decision-01-compute-choice.md`, `decision-02-storage-choice.md`, `decision-03-build-design.md`, `measurement-summary.md`.
  - Deleted placeholders: `.gitkeep` in populated Milestone C directories `evidence/00-baseline/`, `01-r1-ec2/`, `02-r2-network/`, `03-r3-iam/`, `04-r4-ebs/`, `05-r5-s3/`, `06-r6-docker/`, `07-r7-aws-cli/`, `08-r8-operations/`, `final/`, `report/`, `research/` (12 Stage 7 placeholders) plus `evidence/09-research/.gitkeep` (1 final-closure placeholder). Each was 0 bytes (`e3b0c442…`). Research records remain in the canonical `submission/milestone-c/research/` directory; the former `evidence/09-research/` directory held no independent evidence and was removed after its `.gitkeep` was deleted.
- **Preservation:** all existing Milestone C evidence images/logs/fixtures, `submission/milestone-b/`, and `docs/archive/` remain unchanged. `.dockerignore` is the only configuration file edited (added `submission/` after confirming the Dockerfile copies only `requirements.txt`, `app/`, and `run.py`); `submission/milestone-c/evidence/09-research/.gitkeep` was removed as the sole file in an empty placeholder directory. No application source, test, Dockerfile, Compose, `.env.example`, requirements, script, evidence image/log/fixture, or historical record was edited, renamed, or deleted. Ignored local artifacts (`.env`, `.venv/`, caches, editor files) were not read or printed; `.env` was never opened.
- **Earlier local test check (not re-run):** `source .venv/bin/activate && python -m pytest -q` → **92 passed in 2.41s** (2026-12-17 documentation phase). Tests use in-memory SQLite and a fake S3 client; this is not PostgreSQL/S3/AWS integration evidence.
- **Implementation verified by static inspection:** Flask/Jinja2 task CRUD/filter/status/confirm-delete workflows; server-side validation; `/health` checks database connectivity and `tasks` table; SQLAlchemy models plus optional one-to-one `TaskAttachment`. S3 helpers use boto3's default credential provider chain, fixed extension/declared-MIME allowlist, default 5 MB configurable limit, stable key `tasks/<task_id>/attachment`, presigned GET redirect (default 300 s, max 604800 s), and no S3 delete APIs. `Dockerfile` uses `python:3.12-slim`, requirements-first dependency cache, non-root `app`, Gunicorn 2 workers; `.dockerignore` excludes VCS, caches, secrets, docs, tests, `submission/`, and local data. `compose.yaml` provides `web`+`db`, health checks, restart policy, unpublished 5432, named volume; `compose.ec2.yaml` adds port 80 `!override` and EBS bind mount via `EBS_DATA_DIR`. `scripts/aws/inspect-resources.sh` is tracked executable `100755` and read-only.
- **Evidence baseline:** R1–R8 folders hold captured PNGs, fixtures, `MC-R6-01-docker-build-measurement.txt`, C2.2 design note, and C1.1 historical blocker record. All 18 R6/R8 PNGs remain tracked/reviewed; documented limitations include `MC-R3-02` duplicate of `MC-R3-01`, mislabeled `MC-R3-03`, overlapping `MC-R6-08`–`10`, and prepared-procedure files `MC-R1-05`, `MC-R2-05/06`, `MC-R4-06/07`. Those historical files were not rewritten into transcripts.
- **No live AWS revalidation or Docker re-execution:** earlier C1.1 local credential probe failed with `NoCredentials` (exit 253; STS exit 253). Current AWS resource state, account charges/credit balance, and cleanup execution are unverified. Stage 3 reused existing reviewed 2026-12-17 public pricing references without new network lookup; Stage 4 verified build inputs against measured commit `9850601` via read-only diff (no output); final closure pass added only `submission/` to `.dockerignore` and did not change measured Dockerfile/image inputs.
- **Documentation-only static review:** no confirmed functional source/configuration defect was found that warrants changing working code/config. Known limitations remain documented: no authentication or CSRF protection; HTTP-only public endpoint; attachment validation checks extension/declared MIME/size but not magic bytes; S3 objects/versions never deleted by app; single-instance/no HA; no CloudWatch alarms evidenced; exact IAM policy/trust statements not captured; cleanup untested. Build-context hygiene: the Dockerfile copies only `requirements.txt`, `app/`, and `run.py`; `.dockerignore` now also excludes `submission/`, so repository documentation/evidence is not sent in the Docker build context while all required build inputs remain included.
- **Final report/PDF:** after PR #1 was merged, GitHub Actions regenerated the PDF from the current Markdown and committed it to `main` (`41a4895a93213ce128c92e8a4c15a4028f2ce5a3`). `pdfinfo` reports **12 A4 pages**, 595.28 × 841.89 pts, and 854,512 bytes. `pdftotext` extraction and workflow checks confirmed Appendix B, Appendix C, and the `READY FOR SUBMISSION` statement is present. The Markdown/PDF are synchronized as of 2026-12-18; course-specific per-member AI attribution/model details and tested-cleanup evidence remain conditional only if required by the rubric.

## As-built architecture

- EC2 `i-07cebb64a1b4a26b3` (`t3.small`, `us-east-1a`, running) in public subnet `10.20.1.0/24` of custom VPC `vpc-013a17ff76dea6c59` `10.20.0.0/16`; public route `0.0.0.0/0` → IGW `igw-003ea406b77452827`; private subnet `10.20.2.0/24` has local route only and no workload/NAT Gateway.
- Security Group `sg-0c87bae3546ee0684`: HTTP 80 from `0.0.0.0/0`, SSH 22 from restricted prefix list plus `/32`, no TCP 5432 rule; PostgreSQL also unpublished by Compose and reached at `db:5432` on internal Compose network.
- Instance profile `LabInstanceProfile` / role `LabRole` (7 attached policies, 3 customer-managed VocLab policies shown); no static credentials in app. Policy simulator captured `ImplicitDeny` for restricted `iam:CreateUser`, not an actual denied API call; no written instructor acceptance/WAIVER is on file.
- Separate 20 GiB gp3 EBS volume `vol-026424a47d8678b69` attached and bind-mounted at `/mnt/study-data` to PostgreSQL data; snapshot `snap-055ff8d0859a2e24e` completed; restored 20 GiB `vol-09af7c0a174d357f0` attached; restored DB row `EBS-PERSISTENCE-TEST` shown. Inventory includes 48 GiB gp3 total (8 GiB root + two 20 GiB volumes).
- Private S3 bucket in `us-east-1`, versioning enabled, Block Public Access all on; key `tasks/1/attachment` preserves versions 124 B current and 90 B previous. Dynamic public IPv4 after stop/start (`3.238.89.157`, `3.218.143.114`); no Elastic IP evidenced.
- Diagram/source: [Milestone-C-Architecture.png](submission/milestone-c/final/Milestone-C-Architecture.png) (SHA-256 `b5c695fe72e902fcbf4cdc69bfdbb42adf56640d141094e9c6afd8c90886c65f`) and [DOT source](submission/milestone-c/final/Milestone-C-Architecture.dot) (SHA-256 `e2734d6f8d52ab893f028e750ce31317cb3402bed1af55e8c45a803fa7f24486`); unchanged in this pass, rendered PNG verified byte-identical to a fresh Graphviz render at dpi=130 during Stage 5.

## R1–R8 final status

| Requirement | Final status | Verification basis / evidence | Attachment limitation / independent verification |
|---|---|---|---|
| R1 — EC2 | **PASS** | Owner-confirmed deployed workflow execution; captured instance/status/AMI (`MC-R1-04`), public health/pages; implementation inspected | No attached deployed workflow or original bootstrap transcript (`MC-R1-05` prepared); not independently re-executed |
| R2 — VPC/network | **PASS** | Owner-confirmed allowed + blocked TCP 5432/SSH paths; captured VPC/subnets/routes/IGW/SG/no 5432 rule | No attached external probe command outputs/source context (`MC-R2-05/06` prepared) |
| R3 — IAM | **PASS; not WAIVED** | Owner-confirmed IAM tests; captured STS identity (`MC-R3-04`), role attachment (`MC-R3-01`), simulator `ImplicitDeny` (`MC-R3-05`), matrix (`MC-R3-06`); credential-chain inspection | Simulator not actual denied API call; exact policy/trust statements not captured; `MC-R3-02` duplicate/`MC-R3-03` global policy list; no written acceptance/WAIVER |
| R4 — EBS | **PASS** | Owner-confirmed EBS snapshot/restore and EC2 stop/start persistence; captured volume/snapshot/restored volume/mount/row (`MC-R4-02`–`05`) and container-recreation persistence (`MC-R6-07`) | Restored-volume-ID→device→mount→bind→row chain not explicitly attached (`MC-R4-06` gap); no stop/start transcript (`MC-R4-07` prepared) |
| R5 — S3 | **PASS** | Captured actual bucket/versioning/BPA/upload/download/two versions; role-authorized app access and no-delete helpers inspected; owner-confirmed | Optional only: direct unsigned-object denial and explicit presigned-URL/expiry capture not attached |
| R6 — Docker | **PASS — evidence-based** | Implemented improvements inspected (requirements-first cache; non-root `app`); captured Compose health/non-root/bind/network/logs/DB recreation/manual restart (`MC-R6-02`–`10`); isolated local clean deployment `MC-R6-11` PASS; build measurement `MC-R6-01`; owner-confirmed deployed operations | No attached fresh-clone/EC2 redeploy transcript; `MC-R6-08`–`10` overlap; no cold-cache/source-only/alternative-image/root-comparison measurement |
| R7 — AWS CLI | **PASS** | Captured actual help/inventory outputs (`MC-R7-01`–`04`); executable read-only script inspected; owner-confirmed execution | Independent live re-run not performed |
| R8 — Operations | **PASS** | Captured baseline metrics/status/logs; isolated local failure/recovery PASS (`MC-R8-10`); finalized cost estimate (`MC-R8-11`) and cleanup plan/validation (`MC-R8-12`/`13`); owner-confirmed required operations | Attached failure/recovery transcript is isolated local only; cleanup execution not specifically established (approval-gated/NOT TESTED); no Pricing Calculator export/account charges/credit check |

## T1–T8 final status

Full records with objective, environment, steps/inputs, expected/actual results, execution basis, attachment limitation, date, and evidence references: [T1-T8-test-records.md](submission/milestone-c/report/T1-T8-test-records.md).

| Test | Final status | Verification basis / limitation |
|---|---|---|
| T1 Reachability | **PASS** | Owner-confirmed deployed workflow execution + public `/health` and attachment captures; no attached workflow transcript (`MC-R1-05` prepared) |
| T2 Container cooperation | **PASS** | Captured actual output (`MC-R6-02/03/05/06`, `MC-R8-04`); not independently re-executed |
| T3 Persistence | **PASS** | Captured container-recreation persistence (`MC-R6-07`) and bind mount (`MC-R6-04`); EC2 stop/start persistence owner-confirmed without attached transcript |
| T4 Storage protection | **PASS** | Captured actual versioning/BPA/upload/download/two versions (`MC-R5-02/03/05/06/07`); optional direct-denial/presign-string capture absent |
| T5 Recovery | **PASS** | Owner-confirmed snapshot/restore execution; captured snapshot/volume/mount/row (`MC-R4-02`–`05`); full mapping chain not attached (`MC-R4-06`) |
| T6 Security | **PASS; not WAIVED** | Owner-confirmed allowed + two blocked paths and IAM test; captured configuration/allowed paths, STS identity, simulator `ImplicitDeny`; blocked probe outputs/exact policy statements not attached; no written waiver |
| T7 Automation | **PASS** | Captured actual output (`MC-R7-01`–`04`) + executable read-only script inspected; owner-confirmed; independent live re-run not performed |
| T8 Operational failure | **PASS** | Owner-confirmed project-environment failure diagnosis/recovery; attached isolated local transcript `MC-R8-10`; no production transcript attached; `MC-R6-08`–`10` overlap |

**No test or requirement is WAIVED** (no written instructor acceptance on file). Isolated local Compose/failure-recovery evidence (`MC-R6-11`, `MC-R8-10`) and the earlier local pytest result were reviewed as existing captures and not re-executed during the Stage 2–7 documentation finalization passes or final consolidation/closure pass; no AWS, Docker, pytest, application, network, deployment, or build command was executed during the final closure audit.

## Completed stages and history

- **C0.1–C0.2:** workspace and initial requirement tracking created.
- **C1.1:** local read-only AWS inventory blocked by `NoCredentials` (exit 253); blocker record saved.
- **C2.1–C2.2:** S3 attachment reconnaissance and design documented; later S3 attachments implemented with tests; R1–R7 evidence captured; read-only inventory script and `MC-R6-01` measurement added; 2026-12-16 reconciliation tracked R6/R8 captures.
- **Stage 1 — Documentation closure (COMPLETE):** reconciled README/status/evidence index/report/records; all R1–R8 and T1–T8 statuses aligned with captured output and/or owner-confirmed execution; documented prepared-procedure/attachment gaps, no WAIVED items, approval-gated cleanup; isolated local Compose/failure evidence retained as local-only.
- **Stage 2 — T1–T8 test records (COMPLETE):** added explicit objective, environment, steps/inputs, expected result, actual result, status, execution basis, evidence-attachment limitation, date, and verified evidence references for all eight tests; preserved statuses and evidence.
- **Stage 3 — AWS cost + cleanup (COMPLETE):** finalized estimate (`us-east-1`; full-month ~$23.87 with 5 GiB S3 placeholder / ~$23.75 actual bytes; 160-hour scenario ~$9.10) distinguishing observed/assumed/estimated values and hidden charges, not a bill/calculator export; finalized cleanup plan/validation protecting `LabRole`/`LabInstanceProfile`/base AMI, with safe order/unknown-state flags; cleanup execution remains **NOT TESTED/approval-gated**.
- **Stage 4 — Research decisions + Docker experiment (COMPLETE):** finalized three decision records (alternatives, criteria, sources, labeled evidence, choice, limitations) and measurement summary; verified requirements-first caching and non-root `app`; measured 303.49 s → 1.99 s unchanged cached rebuild (derived 301.50 s / ~152.5× / 99.34% reduction; image 320,361,607 bytes) with explicit non-cold-cache/single-session limitations and unchanged build inputs versus measured commit. Final closure pass added only `submission/` to `.dockerignore`; no measured Dockerfile/image inputs changed.
- **Stage 5 — Architecture + README (COMPLETE):** verified architecture DOT/PNG against implementation/evidence, tightened legend wording, regenerated PNG byte-identical to fresh Graphviz render at dpi=130; reconciled README startup/health/config/routes/teardown/security/limitations/links.
- **Stage 6 — Final report + contributions + AI declaration (COMPLETE for repository-verifiable review; superseded on owner-only fields by final closure):** audited report Markdown/PDF against specification, evidence, records, decisions, cost/cleanup, IAM matrix, README, diagram, and commit history; originally regenerated verified 12-page PDF and marked Appendix B/C pending without invented entries; final closure pass completed Appendices B/C with Milestone A roster/scope and known AI-assistance records plus marked owner-confirmation fields.
- **Stage 7 — Final static QA + repository organization (COMPLETE locally):** confirmed report Markdown renders to the stored build HTML (normalized exact match; 12-page PDF at that time), verified all mutable documentation relative links and evidence references, checked preservation/paths/diff/whitespace/secret-safe tracked content/Git state, condensed repetitive status prose, added README status note, refreshed evidence index/checklist, and removed 12 redundant 0-byte `.gitkeep` placeholders from already-populated Milestone C directories (retained `09-research/.gitkeep` at that time; removed in final closure pass).
- **Final consolidation/closure pass (pre-merge snapshot):** completed report Appendices B/C, consolidated research records, added `submission/` to `.dockerignore`, reconciled documentation, and verified a 13-page pre-merge PDF. That PDF was superseded after PR #1 was merged by the final 12-page A4 PDF documented above and committed as `41a4895a93213ce128c92e8a4c15a4028f2ce5a3`. The post-merge workflow validated the current Markdown/PDF text, Appendices B/C, and readiness statement. No application source, AWS resource, or evidence artifact was changed by the post-merge PDF generation.
