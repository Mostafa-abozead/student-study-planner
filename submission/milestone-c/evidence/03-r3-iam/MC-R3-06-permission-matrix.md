# IAM permission matrix (identity and simulation captured; policy scope incomplete)

**Status:** **PASS — owner-confirmed successful execution; not independently re-executed during documentation closure; not WAIVED (no written instructor acceptance on file).** The project owner confirmed on 2026-12-17 that all AWS-related tests and operations required for the project were successfully performed, including the required IAM permission/restricted-action testing in the lab environment. Required permissions, an STS caller-identity capture, and a policy-simulator result are documented. This is **not** a complete IAM policy audit: exact attached policy statements and trust-policy contents are not captured.

## Observed identity and policy attachments

- `MC-R3-01-instance-role.png` shows the EC2 instance role/profile view: `LabRole` with instance profile `LabInstanceProfile` and **seven attached policies**, including three customer-managed policies whose names are visible only in truncated form (vocational-lab policies). The screenshot does not expand policy actions.
- `MC-R3-02-role-permissions.png` is byte-identical to `MC-R3-01` and is not independent evidence.
- `MC-R3-03-policy-details.png` shows the global IAM Policies list (1,655 policies), not the policies attached to `LabRole`; it is not role-permission evidence.
- `MC-R3-04-sts-caller-identity.png` captures `aws sts get-caller-identity` from the EC2-hosted shell and shows the caller is an assumed `LabRole` session associated with the instance. It proves identity only at capture time; account/user identifiers visible in the screenshot are intentionally not repeated here.
- `MC-R3-05-denied-action-simulation.png` captures `aws iam simulate-principal-policy` for `iam:CreateUser` against `LabRole`; the result is `ImplicitDeny`. This is a policy-simulator result, **not** an attempted `CreateUser` API request and not proof of the service's runtime response.
- No static access keys are stored in the application repository, `Dockerfile`, Compose environment, or `.env.example`. The application uses boto3's default credential provider chain (`app/storage.py`), matching an EC2 instance profile in the deployed environment.

The official specification restricts creating IAM users, roles, and policies in the learner lab. Its R3 fallback says to analyze available policy and provide an equivalent documented test when a required operation is restricted. The captured `simulate-principal-policy` evaluation of the restricted `iam:CreateUser` action is a reasonable equivalent and avoids a prohibited IAM mutation. The owner confirmed on 2026-12-17 that the required AWS/IAM tests/operations were successfully performed; no written instructor acceptance/WAIVER is on file, so the item is **not WAIVED**, and the simulation must not be described as a real denied API call. The simulation also does not establish least privilege or reveal the exact attached policy statements.

## Matrix

| Principal / path | Operation needed | Target resource | Intended/required permission | Captured evidence | Status / gap |
|---|---|---|---|---|---|
| Deployed `web` container via `LabInstanceProfile` → `LabRole` | Upload/replace attachment (`PutObject`) | Configured private S3 bucket, key `tasks/<task_id>/attachment` | `s3:PutObject` on `arn:aws:s3:::<bucket>/tasks/*` | Upload and replacement shown in `MC-R5-05`/`MC-R5-06` task pages; version history `MC-R5-07`; implementation reviewed | **Captured/observed through application workflow; exact policy statement not captured** |
| Deployed `web` container via `LabRole` | Read current object to roll back failed metadata commit (`GetObject`) | Same key prefix | `s3:GetObject` on `arn:aws:s3:::<bucket>/tasks/*` | Code path reviewed in `app/storage.py` / `app/routes.py`; download flow captured in `MC-R5-06` | **Implemented; direct GetObject call/denial not independently captured** |
| Browser receiving redirect | Download through short-lived presigned GET URL | Object `tasks/<task_id>/attachment` | URL signed by role credentials; object remains private; Block Public Access on | `MC-R5-03` BPA on; `MC-R5-06` download; `MC-R5-07` version list | **Implemented/captured; explicit presigned URL string and expiry not captured** |
| Operator/EC2 host using role credentials | Inspect bucket versioning, Block Public Access, object versions | S3 bucket and objects | Read/list S3 configuration and versions (`GetBucketVersioning`, `GetPublicAccessBlock`, `ListBucketVersions`/object listing) | `MC-R3-04` identity; `MC-R5-07` boto3 version listing; `MC-R7-04` script output; `MC-R8-07`–`08` | **Captured at screenshot time; no live revalidation from this workspace** |
| Operator/EC2 host AWS CLI | Read-only EC2/EBS inventory (instances, volumes, snapshots) | Account resources in `us-east-1` | `ec2:DescribeInstances`, `ec2:DescribeVolumes`, `ec2:DescribeSnapshots` (owner `self`) | `MC-R3-04` identity; `MC-R7-02`, `MC-R7-03`; script `scripts/aws/inspect-resources.sh` | **Captured at screenshot time; no live revalidation from this workspace** |
| Operator/EC2 host using role credentials | STS identity check | Account | `sts:GetCallerIdentity` | `MC-R3-04` shows an assumed `LabRole` session associated with the instance | **Captured at screenshot time; no live revalidation from this workspace** |
| `LabRole` / operator | Restricted-action test (`iam:CreateUser`) | IAM | Deny expected in learner lab | `MC-R3-05` shows `simulate-principal-policy` → `ImplicitDeny` | **Equivalent documented simulation captured under the specification's restriction fallback; no actual CreateUser request was attempted** |
| Team / lab account owner | Create/delete IAM users, roles, policies | IAM | Not permitted in learner lab | Spec states restricted; captures show pre-provisioned `LabRole` | **Restricted by lab design; no team-created IAM resources** |
| Application/task user | Task CRUD and attachment upload/download | Flask app / PostgreSQL / S3 through app | No application authentication; anyone reaching task detail page can perform actions | Code and templates reviewed; `MC-R5-05`/`MC-R5-06` | **Documented MVP limitation; not an IAM control** |

## Remaining evidence-attachment limitations / notes

0. **Execution status:** PASS on owner confirmation (2026-12-17) of successful required AWS/IAM tests/operations; not independently re-executed during documentation closure; not WAIVED. No repeat IAM/AWS test is requested.
1. Do **not** retry `iam:CreateUser`: the simulator result is the safe equivalent for the lab-restricted operation; no user, role, or policy was created.
2. The exact attached role-policy statements and trust relationship remain unavailable in repository evidence. If permitted by the lab, capture them read-only; otherwise retain this limitation and the existing role/policy-name capture.
3. This workspace has no usable AWS CLI credentials (read-only STS probe exit 253), so the identity and policy were not independently revalidated live.
4. Do not copy account identifiers, credentials, or tokens into this matrix; redact visible account-specific metadata in distributed screenshots if required by course policy.
