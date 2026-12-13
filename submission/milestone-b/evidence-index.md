# Milestone B Evidence Index

This index lists the screenshot files actually present and reviewed. “Present” means the image exists and was visually inspected; it does not imply a live recheck of AWS resources. The B-02 Compose command results are recorded in the report, but there is no Compose-services screenshot.

The four local workflow screenshots are stored in [evidence/01-local-docker/](evidence/01-local-docker/) as found; they were not moved. [evidence/02-application-workflow/](evidence/02-application-workflow/) currently contains no screenshots.

| Evidence file | Purpose | Status |
|---|---|---|
| `evidence/01-local-docker/MB-01-compose-services.png` | Compose service and health screenshot | **PENDING** — this file does not exist. |
| [evidence/01-local-docker/01-task-created.png](evidence/01-local-docker/01-task-created.png) | Task detail after creation | **PRESENT — reviewed** |
| [evidence/01-local-docker/02-task-updated.png](evidence/01-local-docker/02-task-updated.png) | Updated task detail | **PRESENT — reviewed** |
| [evidence/01-local-docker/03-task-visible-in-list.png](evidence/01-local-docker/03-task-visible-in-list.png) | Task visible in the list | **PRESENT — reviewed** |
| [evidence/01-local-docker/04-task-persisted-after-refresh.png](evidence/01-local-docker/04-task-persisted-after-refresh.png) | Updated task detail after refresh | **PRESENT — reviewed** |
| [evidence/03-aws-infrastructure/01-vpc-details.png](evidence/03-aws-infrastructure/01-vpc-details.png) | VPC details | **PRESENT — reviewed; screenshot state only** |
| [evidence/03-aws-infrastructure/02-subnets-and-routes(private).png](<evidence/03-aws-infrastructure/02-subnets-and-routes(private).png>) | Private subnet and route table | **PRESENT — reviewed; screenshot state only** |
| [evidence/03-aws-infrastructure/02-subnets-and-routes.(public).png](<evidence/03-aws-infrastructure/02-subnets-and-routes.(public).png>) | Public subnet and route table | **PRESENT — reviewed; screenshot state only** |
| [evidence/03-aws-infrastructure/03-ec2-instance-details.png](evidence/03-aws-infrastructure/03-ec2-instance-details.png) | EC2 instance details and displayed state | **PRESENT — reviewed; screenshot state only** |
| [evidence/03-aws-infrastructure/04-security-group-inbound-rules.png](evidence/03-aws-infrastructure/04-security-group-inbound-rules.png) | Inbound Security Group rules | **PRESENT — reviewed; screenshot state only** |
| [evidence/03-aws-infrastructure/05-internet-gateway.png](evidence/03-aws-infrastructure/05-internet-gateway.png) | Internet Gateway and attachment | **PRESENT — reviewed; screenshot state only** |

AWS screenshots are not evidence of current endpoint reachability. Raw console images contain account/contact details in the interface; restrict access and redact copies before external distribution.
