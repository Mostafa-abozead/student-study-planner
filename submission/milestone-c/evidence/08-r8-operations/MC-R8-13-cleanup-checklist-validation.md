# R8 cleanup checklist validation — non-destructive review only

**Review date:** 2026-12-17 (Stage 3 cleanup documentation finalization review).
**Status:** Finalized checklist reviewed non-destructively; live cleanup execution not specifically established and **NOT TESTED in attached records**; current-state inventory not independently verified.
**Scope:** Read-only comparison of finalized `MC-R8-12` with existing point-in-time evidence (`submission/milestone-c/evidence/` captures dated 2026-12-16 where recorded), repository configuration, and project safety constraints. The owner confirmed on 2026-12-17 that required AWS-related project tests/operations were successfully performed, but that general confirmation did not specifically establish destructive cleanup execution and no cleanup transcript/date/operator/result is attached. No AWS API/Console access was available from this workspace (earlier C1.1 failed with `NoCredentials`, exit 253; STS returned exit 253). No AWS resource was stopped, detached, deleted, emptied, or modified. No application, Docker, network, or AWS test was executed during Stage 3.

## Classification legend

- **Verified (historical evidence):** the resource/action context appears in reviewed 2026-12-16 evidence. This does **not** assert current AWS existence or state.
- **Not verified:** no current read-only evidence is available, or the item is an outcome requiring an actual cleanup run.
- **Requires owner/instructor approval:** a state change or project/lab decision is needed before proceeding.
- **Destructive action:** deletion/termination/irreversible removal of data or infrastructure; prohibited in this review.

## Finalized checklist item review

| MC-R8-12 item / section | Classification | Review result / limitation |
|---|---|---|
| Pre-cleanup: demo complete; evidence preserved in Git | Not verified | Owner confirmed required AWS-related tests/operations were successfully performed, but explicit demo-recording/demonstration completion is not separately recorded. Repository HEAD `f07b9c9` tracks all existing evidence; Stage 1–7 and final consolidation/closure documentation edits (plus `.dockerignore` and `.gitkeep` deletions) remain modified/uncommitted in the working tree until owner review/commit, and no staging/commit was done. "Demo complete/all evidence in Git" is not yet verified. |
| Pre-cleanup: owner/instructor retention condition and authorization | Requires owner/instructor approval | Not knowable from repository evidence. Obtain explicit approval before any stop/delete action. |
| Pre-cleanup: current learner-lab credit/billing status | Not verified | Billing/Cost Explorer access is restricted/unavailable; no current bill or credit balance was inspected. |
| Pre-cleanup: record current IDs/states with read-only inventory | Not verified (current); Verified (historical evidence) | Existing captures/docs show EC2 `i-07cebb64a1b4a26b3`, three gp3 volumes (8 GiB root + 20 GiB data `vol-026424a47d8678b69` + 20 GiB restore-test `vol-09af7c0a174d357f0`), snapshot `snap-055ff8d0859a2e24e`, S3 bucket configuration (name not reproduced), VPC `vpc-013a17ff76dea6c59`, subnets `10.20.1.0/24`/`10.20.2.0/24`, IGW `igw-003ea406b77452827`, SG `sg-0c87bae3546ee0684`, and route tables. IDs are historical, not live-validation output; root volume ID is not captured. No bucket name/credential was copied here. |
| Unknown resources: Elastic IP, root volume ID, additional volumes/snapshots/AMIs/ENIs, NAT/LB/Route 53/managed DB | Not verified / requires confirmation | Cannot determine from historical captures alone. Checklist marks these as unknown/requiring live read-only inventory and owner confirmation; no absence is assumed. |
| Stop EC2 instance | Requires owner/instructor approval | Reversible but changes production state and public reachability; not performed. |
| Terminate EC2 instance | Destructive action; requires approval | Irreversible compute removal and may auto-delete root storage; not performed. |
| Detach/delete EBS volumes (root/data/restore-test) | Destructive action; requires approval | Risks persistent PostgreSQL data; no detach/delete performed. |
| Delete EBS snapshot | Destructive action; requires approval | Removes recovery point; not performed. |
| Empty versioned S3 bucket: list/delete all versions and delete markers, then delete bucket | Destructive action; requires approval | Checklist explicitly accounts for all versions and delete markers (and multipart uploads if present) before `delete-bucket`; irreversible attachment/version loss; no S3 delete operation performed. |
| Check/release Elastic IP | Not verified; release is destructive/state-changing | No current inventory; do not release based on absence in old screenshots. Checklist requires live check/owner confirmation. |
| Confirm no NAT/load balancer/Route 53/managed DB/other billable service | Not verified (current) | Historical evidence did not show these services; no current account inventory. Checklist requires live check and owner confirmation before assuming none. |
| Delete SG (non-default/project), detach/delete IGW, delete subnets/routes, delete VPC | Destructive action; requires approval | Safe dependency order requires compute/ENI removal and IGW detachment first; not performed. Lab-managed/default resources are excluded from deletion. |
| Preserve `LabRole` / `LabInstanceProfile` and pre-provisioned base AMI/lab defaults | Verified as project rule (current state not revalidated) | Existing role screenshot and assignment restrictions identify these as lab-managed; checklist explicitly prohibits deleting/modifying them. |
| Post-cleanup read-only inventory verification | Not tested | No cleanup occurred; no credentials available. |
| Post-cleanup Learner Lab credit/billing verification | Not tested | Requires account/dashboard access and billing delay; restricted by lab instructions. |
| New cleanup execution record (date/operator/action/result/retained resources) | Not applicable until authorized cleanup | No cleanup actions were performed; historical `MC-R8-12`/evidence must not be overwritten. |
| `docker compose down -v` | Destructive action (local); prohibited | Not run. The isolated local R6/R8 test volume was retained. EC2-safe container stop command (`docker compose -f compose.yaml -f compose.ec2.yaml down`) is not AWS resource cleanup. |

## Validation checks performed (Stage 3)

- [x] Cleanup plan distinguishes project-created resources from pre-provisioned lab-managed `LabRole`/`LabInstanceProfile` and base AMI; protected resources are excluded from deletion.
- [x] Cleanup covers EC2, root/data/restore-test EBS volumes, snapshot, S3 objects/versions/delete markers/bucket, Elastic IP check, Security Group, Internet Gateway, custom route tables, subnets, VPC, and unknown/other billable resources.
- [x] Safe dependency order places reversible stop first, then termination/compute-dependent storage, snapshot, S3 versions/delete markers/bucket, any Elastic IP, network resources after ENI/compute removal, VPC last, then post-cleanup read-only/billing verification.
- [x] Historical resource IDs/quantities are labeled point-in-time evidence, unknown current state is explicitly marked requiring confirmation, and no resource ID/existence was invented.
- [x] Ongoing-charge and evidence-retention guidance is included: repository evidence must be retained; live resources are not needed as submission artifacts but remain untouched until authorization; protected lab resources are never deleted.
- [x] Cleanup execution remains **NOT TESTED / approval-gated**; no completion is claimed.

## Outcome

This is a non-destructive checklist review, not a cleanup execution or proof of current cloud inventory. Historical evidence can seed a future owner-approved inventory, but it cannot validate live identifiers or dependency ordering. Every AWS state-changing/destructive action remains unperformed and approval-gated. Do not mark the checklist checkboxes complete based on this review.

**Test result:** NOT TESTED — cleanup execution not specifically established; no AWS cleanup or live inventory validation performed.
**Validation result:** Finalized checklist review complete; cleanup execution remains approval-gated/open unless the owner explicitly confirms cleanup execution with date/operator/result in a new record.
