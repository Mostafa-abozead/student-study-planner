# Milestone C final submission checklist

**Status date:** 2026-12-17

**Purpose:** Organize the final CSE363 submission and show exactly what is complete versus what the owner must still provide or approve. Existing evidence images, the accepted `submission/milestone-b/` package, and `docs/archive/` were preserved unchanged.

## A. Deliverables and links

- [x] Source code, `requirements.txt`, `Dockerfile`, `compose.yaml`, `compose.ec2.yaml`, `.dockerignore`, `.env.example` — present in repository.
- [x] Reconciled [README](../../../README.md) with prerequisites, local startup, AWS deployment procedure, configuration, routes, tests, troubleshooting, teardown, and documentation links.
- [x] Final technical report: [Milestone-C-Report.md](../report/Milestone-C-Report.md) and [rendered PDF](../report/Milestone-C-Report.pdf) (13 pages total: 9 main-body pages excluding cover/references/appendices; A4).
- [x] T1–T8 test records: [T1-T8-test-records.md](../report/T1-T8-test-records.md).
- [x] Evidence index with actual paths and statuses: [evidence-index.md](../evidence-index.md).
- [x] As-built AWS architecture diagram: [Milestone-C-Architecture.png](Milestone-C-Architecture.png) with [editable DOT source](Milestone-C-Architecture.dot). Distinguishes deployed resources from conceptual private-subnet placement and explicitly marked undeployed services.
- [x] Research decisions (3) + measurement summary:
  - [decision-01-compute-choice.md](../research/decision-01-compute-choice.md)
  - [decision-02-storage-choice.md](../research/decision-02-storage-choice.md)
  - [decision-03-build-design.md](../research/decision-03-build-design.md)
  - [measurement-summary.md](../research/measurement-summary.md)
- [x] IAM permission matrix: [MC-R3-06-permission-matrix.md](../evidence/03-r3-iam/MC-R3-06-permission-matrix.md).
- [x] Cost analysis (region, assumptions, pricing caveats, hidden charges, owner price-refresh placeholder): [MC-R8-11-cost-estimate.md](../evidence/08-r8-operations/MC-R8-11-cost-estimate.md).
- [x] Cleanup checklist (explicitly **NOT TESTED**): [MC-R8-12-cleanup-checklist.md](../evidence/08-r8-operations/MC-R8-12-cleanup-checklist.md).
- [x] Reusable CLI script: [scripts/aws/inspect-resources.sh](../../../scripts/aws/inspect-resources.sh).
- [x] References listed in report section "References"; report and evidence index linked from README/PROJECT_STATUS.
- [x] Project status reconciled: [PROJECT_STATUS.md](../../../PROJECT_STATUS.md).
- [ ] Optional final ZIP/archive: not created in this pass; generate only if course submission requires a single archive. If generated, exclude `.env`, credentials, caches, `.venv`, and include `docs/archive`/Milestone B only if package instructions require them.

## B. Evidence acceptance status (do not overstate)

- [x] All 18 R6/R8 PNGs confirmed tracked at HEAD `4238bee` and reviewed; no evidence image was modified, renamed, or deleted.
- [x] Evidence index distinguishes Implemented / Captured / Reviewed / Verified by captured output / Missing or not independently re-run.
- [x] No test marked PASS without captured expected/actual output; T1 and T6 remain partial/not PASS; T8 passes only for the isolated local stack (production NOT TESTED).
- [x] R6 build comparison wording fixed as **initial timed build (303.49 s) vs unchanged cached rebuild (1.99 s), not a cold-cache benchmark**.
- [x] Public IPv4 dynamic note included; no address treated as permanent.
- [x] Private subnet shown as conceptual/no workload; no undeployed service depicted as deployed.
- [x] No live AWS check claimed; C1.1 `NoCredentials` blocker recorded.
- [x] Local documentation-phase pytest run actually executed: `source .venv/bin/activate && python -m pytest -q` → `92 passed in 2.41s` (SQLite/fake S3 only, not PostgreSQL/S3/AWS integration).
- [x] Isolated Compose build/start, task workflow, health, DB recreation persistence, and isolated database-failure diagnosis/recovery captured in `MC-R6-11` and `MC-R8-10`; their project-specific named volume was retained after stopping only test containers.

## C. Owner must still provide or approve (placeholders/pre-submission items)

- [ ] **Team roster confirmation:** names in report Appendix B come from the archived Milestone A proposal; confirm all six current members and spelling.
- [ ] **Contribution table:** fill every `[OWNER MUST PROVIDE: ...]` row with actual member task/contribution, date, commit/evidence. Do not submit with placeholders.
- [ ] **AI-assistance declaration:** replace every `[OWNER MUST PROVIDE: ...]` in report Appendix C with tools/models used, tasks assisted, human review/verification, and team acknowledgement.
- [ ] **Pricing estimate:** public T3/EBS/IPv4 rates have been checked and documented in `MC-R8-11-cost-estimate.md`; generate a configuration-specific AWS Pricing Calculator estimate (especially confirm S3 rate), record inputs/date, and verify runtime scenario. No account charges were inspected.
- [ ] **Cleanup testing:** execute cleanup checklist only after demonstration + explicit owner/instructor authorization; record date/operator/results and mark tested.
- [ ] **Remaining evidence captures (if required by instructor/team):**
  - [ ] R1: run prepared `MC-R1-05` against the current public endpoint; capture AMI ID and a bootstrap transcript if available.
  - [ ] R2: run prepared `MC-R2-05/06` from a genuinely external source outside all authorized SSH ranges.
  - [ ] R3: STS identity and `iam:CreateUser` `ImplicitDeny` simulation are captured (`MC-R3-04/05`); seek instructor confirmation that the simulation satisfies the lab-restricted operation fallback. Capture actual attached policy/trust details read-only only if allowed. Do not delete/rename duplicate `MC-R3-02` or mislabeled `MC-R3-03`.
  - [ ] R4: prove restored-volume-to-device/mount/database mapping; perform EC2 stop/start persistence only with explicit owner approval (`MC-R4-07` is NOT TESTED).
  - [ ] R6: `MC-R6-11` verifies an isolated temporary Compose context; a fresh-clone/EC2 clean deployment remains optional/unperformed.
  - [x] R8/T8: isolated diagnosed failure/recovery recorded in `MC-R8-10`; production was not touched. Cleanup remains NOT TESTED and approval-gated.
- [ ] **Optional strengthening:** direct unsigned S3 object URL AccessDenied capture; explicit presigned-URL/expiry capture; image-size comparison.
- [ ] **Git:** review diff; only with explicit approval stage/commit/push. No commit/push/deploy/AWS modification was performed in this pass.

## D. Documentation verification actually performed

- [x] Official specification reviewed (`docs/project-specification.pdf`) for R1–R8, T1–T8, report structure, lab constraints, rubric.
- [x] All existing Milestone C evidence paths/filenames inventoried; existing evidence images unchanged; QA-reviewed R6/R8 evidence cross-checked.
- [x] Markdown/link consistency check executed (181 relative links checked before PDF link addition; re-run result recorded below/final handoff).
- [x] `git diff --check` executed (no whitespace errors if marked here).
- [x] Local pytest executed (`92 passed`).
- [x] Report rendered to `submission/milestone-c/report/Milestone-C-Report.pdf`; `pdfinfo` shows 13 A4 pages total; main body spans pages 2–10 = **9 pages**, within 5–10 excluding cover page 1, references starting page 11, and appendices starting page 12. (Heading extraction via `pdftotext -layout`; pagination depends on LibreOffice rendering.)
- [x] No `.env`, credentials, tokens, or private keys read/printed; no AWS CLI/console mutations performed. A read-only local STS probe was unavailable (exit 253); no cloud state was changed.
- [x] `submission/milestone-b/` and `docs/archive/` untouched.

## E. Submission packaging quick order

1. Fill section C owner placeholders and decide whether to capture remaining evidence gaps.
2. Re-run link check and `git diff --check` after edits.
3. Optionally generate PDF/ZIP and verify archive excludes secrets/caches.
4. Review all changes; commit/push only with explicit approval.
5. Submit repository/package per Canvas instructions and keep existing evidence files intact.
