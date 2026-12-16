# Cleanup checklist — NOT TESTED (approval required)

**Status:** **NOT TESTED.** No resource was stopped, deleted, detached, released, or modified during documentation. Destructive cleanup must not be run until the live demonstration is finished, evidence is preserved, and the project owner/instructor gives explicit authorization. Tick each box only after the action was actually performed and verified; record date, operator, command/console action, and result alongside it. Keep `git` evidence and repository files; this checklist is for AWS resources only.

## Pre-cleanup

- [ ] Confirm live demonstration/demo recording is complete and all required evidence is saved in Git/repository (including logs/screenshots not only on the EC2 host).
- [ ] Confirm no owner or instructor approval condition still requires the EC2 instance, EBS volumes, snapshot, or S3 versions.
- [ ] Confirm current learner-lab credit/billing status if the dashboard is accessible.
- [ ] Record current resource IDs and states with the read-only script or console; do not print credentials or secrets:
  - EC2 instance `i-07cebb64a1b4a26b3`
  - EBS volumes: root volume, data volume `vol-026424a47d8678b69`, restore-test volume `vol-09af7c0a174d357f0`
  - Snapshot `snap-055ff8d0859a2e24e`
  - S3 bucket name from the project owner/configured environment (not reproduced in this repository document)
  - VPC `vpc-013a17ff76dea6c59`, subnets `10.20.1.0/24` and `10.20.2.0/24`, internet gateway `igw-003ea406b77452827`, Security Group `sg-0c87bae3546ee0684`, route tables
- [ ] List any resources created outside this project/account baseline (for example additional volumes, snapshots, Elastic IPs) so they are not missed or accidentally deleted.

## Stop and remove application resources (after authorization)

- [ ] Stop the EC2 instance as a reversible first step; verify its state.
- [ ] Terminate EC2 instance `i-07cebb64a1b4a26b3` when the instance is no longer needed; wait until terminated.
- [ ] Verify attached EBS volumes (root, data, restore-test) are deleted or detached as intended; delete any remaining project-owned volumes (`vol-026424a47d8678b69`, `vol-09af7c0a174d357f0`, and the instance root volume if not already deleted with termination).
- [ ] Delete project-owned snapshot `snap-055ff8d0859a2e24e` if it is no longer required; confirm no other snapshots from this project remain.
- [ ] Empty and delete the project S3 bucket if the owner approves destruction of all object versions:
  - [ ] List object versions and delete markers for the bucket.
  - [ ] Delete all object versions and delete markers (a versioned bucket cannot be deleted while noncurrent versions remain).
  - [ ] Delete the bucket and verify it no longer exists.
- [ ] Check for and release any project-created Elastic IP allocation (none is identified in captured evidence; verify before assuming none exists).

## Network resources (after EC2/ENI dependencies are gone)

- [ ] Confirm no network interfaces or resources still depend on Security Group `sg-0c87bae3546ee0684`; delete project Security Group if not required.
- [ ] Detach and delete Internet Gateway `igw-003ea406b77452827` from VPC `vpc-013a17ff76dea6c59`.
- [ ] Delete project subnets and custom route tables after dependencies are removed.
- [ ] Delete VPC `vpc-013a17ff76dea6c59` and verify deletion succeeds.
- [ ] Do **not** delete pre-provisioned `LabRole` / `LabInstanceProfile` or lab-managed resources; these are provided by the course lab and are not project assets to remove.
- [ ] Confirm no NAT Gateway, load balancer, or other billable service was created; if any exists, check with the owner before deletion.

## Post-cleanup verification

- [ ] Re-run the read-only inventory and confirm no project EC2 instance, project EBS volume, project snapshot, project S3 bucket, or project VPC remains.
- [ ] Confirm Learner Lab credit/billing no longer shows ongoing project charges (accounting for billing delay).
- [ ] Record the execution result, date, operator, and any resources intentionally retained (with reason and owner approval) in this file or an accompanying note; do not overwrite existing evidence.
- [ ] Never use `docker compose down -v` as AWS cleanup; it only affects local Compose volumes and can destroy local data. On EC2, `docker compose -f compose.yaml -f compose.ec2.yaml down` stops containers without deleting EBS data.

**Test result:** `NOT TESTED — pending owner/instructor authorization and live AWS access.`
