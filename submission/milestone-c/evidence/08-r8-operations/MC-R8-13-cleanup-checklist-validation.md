# R8 cleanup checklist validation — non-destructive review only

**Review date:** 2026-12-17  
**Status:** Checklist reviewed; live cleanup and current-state inventory NOT TESTED.  
**Scope:** Read-only comparison of MC-R8-12 with existing point-in-time evidence and the project safety constraints. No AWS API/Console access was available from this workspace (STS returned exit 253). No resource was stopped, detached, deleted, emptied, or modified.

## Classification legend

- **Verified (historical evidence):** the listed resource/action context appears in the reviewed 2026-12-16 evidence. This does not assert current AWS state.
- **Not verified:** no current read-only evidence is available, or the checklist item is an outcome that would require an actual cleanup run.
- **Requires owner/instructor approval:** a state change or project/lab decision is needed before proceeding.
- **Destructive action:** deletion/termination/irreversible removal of data or infrastructure; explicitly prohibited in this review.

## Checklist item review

| MC-R8-12 item | Classification | Review result / limitation |
|---|---|---|
| Demo complete; evidence preserved in Git | Not verified | Demo completion is owner-controlled. The worktree contains untracked evidence/docs and modified files, so “all evidence in Git” is not currently true. No staging/commit was done. |
| No owner/instructor retention condition | Requires owner/instructor approval | Not knowable from repository evidence. Obtain approval before any stop/delete action. |
| Current lab credit/billing status | Not verified | Billing/Cost Explorer access is restricted; no current bill or credit balance was inspected. |
| Record current resource IDs/states using read-only inventory | Not verified (current); Verified (historical evidence) | Existing screenshots/docs show an EC2 instance, three EBS volumes, one snapshot, S3 configuration, VPC/subnets/IGW/SG/route tables. The inventory is point-in-time and was not refreshed. No bucket name or credential was copied here. |
| Resources created outside baseline | Not verified | Cannot determine without current account inventory and owner confirmation. |
| Stop EC2 instance | Requires owner/instructor approval | Reversible but changes production state and public reachability; not performed. |
| Terminate EC2 instance | Destructive action; requires approval | Irreversible compute removal and may remove root storage; not performed. |
| Detach/delete EBS volumes | Destructive action; requires approval | Risks persistent database data; no detach/delete performed. |
| Delete EBS snapshot | Destructive action; requires approval | Removes recovery point; not performed. |
| Empty versioned S3 bucket/delete object versions/delete bucket | Destructive action; requires approval | Irreversible attachment/version loss; no S3 delete operation performed. |
| Check/release Elastic IP | Not verified; release is destructive/state-changing | No current inventory. Do not release based on absence in old screenshots. |
| Check SG/ENI dependencies; remove SG | Not verified; deletion requires approval | No current dependency inspection. No SG rule or resource changed. |
| Detach/delete IGW; delete subnets/routes/VPC | Destructive action; requires approval | Can interrupt connectivity and remove network resources; not performed. |
| Preserve lab-managed LabRole/LabInstanceProfile | Verified as project rule; current resource state not revalidated | Existing role screenshot and assignment restrictions identify these as lab-managed; do not delete them. |
| Confirm no NAT/LB/other billable service | Not verified (current) | Old architecture/evidence did not show these services; no current account inventory. |
| Re-run read-only inventory after cleanup | Not tested | No cleanup occurred; no credentials available. |
| Verify billing/credit after cleanup | Not tested | Requires account access and billing delay; restricted by lab instructions. |
| Record actions/date/operator/retained resources | Not applicable until authorized cleanup | No cleanup actions were performed. |
| `docker compose down -v` | Destructive action; prohibited | Not run. The isolated local R6/R8 test volume was retained. |

## Outcome

This is a non-destructive checklist review, not a cleanup execution or proof of
current cloud inventory. Historical evidence can seed a future owner-approved
inventory, but it cannot validate live identifiers or dependency ordering.
Every AWS state-changing/destructive action remains unperformed and approval-
gated. Do not mark the original checklist checkboxes complete based on this
review.

**Test result:** NOT TESTED — no AWS cleanup or live inventory validation.  
**Validation result:** Review complete; cleanup checklist execution remains open.
