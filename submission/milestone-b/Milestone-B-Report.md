# Milestone B Report

## 1. Project Overview

Student Study Planner is a Flask/Jinja2 coursework task planner. Milestone B demonstrates the PostgreSQL-backed task workflow and its local multi-container setup, with screenshot-supported evidence of the EC2/VPC environment. The application supports creating, listing, filtering, retrieving, editing, status-updating, and confirmed deletion of tasks.

## 2. Application Architecture

The `web` service runs the Flask application under Gunicorn and connects through the Compose network to the `db` PostgreSQL service on port 5432. The Dockerfile uses `python:3.12-slim` and runs the application as a non-root user.

Locally, Compose maps `127.0.0.1:5000` to container port 8000. PostgreSQL has no published host port and stores its data in the named `postgres_data` volume at `/var/lib/postgresql/data`. Both services have health checks, and `web` waits for the database health check. The separate `compose.ec2.yaml` maps web port 80 and expects an `EBS_DATA_DIR` bind mount; those settings alone do not prove an AWS deployment or an attached EBS volume.

## 3. Local Docker Compose Verification

The local B-02 verification was executed on 2026-12-13. Results:

| Check | Result |
|---|---|
| `docker compose config --quiet` | Passed; configuration validation completed with no output. |
| `docker compose build` | Passed. |
| `docker compose up -d` and `docker compose ps` | `web` and `db` were running and reported healthy. |
| `GET http://127.0.0.1:5000/health` | HTTP 200; `{"database":"connected","status":"ok"}`. |
| `GET http://127.0.0.1:5000/tasks` | HTTP 200. |
| PostgreSQL readiness (`pg_isready`) | Accepted connections. |

The database volume remained attached; the verification did not reset or remove it. These results establish local Compose and database readiness at the time of the check, not AWS service health.

## 4. Application Workflow

The following local UI screenshots document the task workflow:

- [01-task-created.png](evidence/01-local-docker/01-task-created.png) shows the task detail after creation.
- [02-task-updated.png](evidence/01-local-docker/02-task-updated.png) shows the edited task.
- [03-task-visible-in-list.png](evidence/01-local-docker/03-task-visible-in-list.png) shows the task in the list.
- [04-task-persisted-after-refresh.png](evidence/01-local-docker/04-task-persisted-after-refresh.png) shows the updated task after refreshing its detail page.

Together, the screenshots support creation, update, list retrieval, and application-level retrieval after refresh. They are UI evidence; no separate SQL row output or captured HTTP mutation response for this task is included.

## 5. AWS EC2 and VPC Setup

The following screenshots show AWS console state at capture time. No live AWS recheck was performed for this report.

- [01-vpc-details.png](evidence/03-aws-infrastructure/01-vpc-details.png): custom `student-study-planner-vpc`, CIDR `10.20.0.0/16`, displayed as available.
- [02-subnets-and-routes(private).png](<evidence/03-aws-infrastructure/02-subnets-and-routes(private).png>): private subnet `10.20.2.0/24`; its displayed route table contains only the local route.
- [02-subnets-and-routes.(public).png](<evidence/03-aws-infrastructure/02-subnets-and-routes.(public).png>): public subnet `10.20.1.0/24` with a default route to an Internet Gateway.
- [03-ec2-instance-details.png](evidence/03-aws-infrastructure/03-ec2-instance-details.png): instance displayed as running, type `t3.small`, with 3/3 status checks passed.
- [04-security-group-inbound-rules.png](evidence/03-aws-infrastructure/04-security-group-inbound-rules.png): HTTP/80 from all IPv4 addresses and source-restricted SSH rules; no PostgreSQL/5432 rule is visible.
- [05-internet-gateway.png](evidence/03-aws-infrastructure/05-internet-gateway.png): Internet Gateway displayed as attached to the custom VPC.

The screenshots do not demonstrate that an application endpoint on EC2 is reachable or that an EBS volume is mounted. No EC2 application URL or successful AWS health-endpoint request is included.

## 6. Security Boundaries, Access Restrictions, and Technical Risks

- The local web port is bound to loopback, and the Compose PostgreSQL service is not published to the host. The EC2 override maps web port 80 on all host interfaces.
- The captured Security Group allows HTTP/80 from all IPv4 addresses. This exposes the HTTP service at the network boundary; the screenshot does not show HTTPS/443. SSH sources are restricted in the displayed rules, but their exact values are intentionally omitted here. No PostgreSQL inbound rule is visible in that Security Group screenshot.
- The AWS screenshots are point-in-time console evidence, not proof of current resource state or application reachability. They also show account/contact details in the console chrome; the report omits those values. Restrict access to the raw images and redact copies before external distribution.
- Application authentication, study-document uploads, and S3 integration are not implemented. A database migration tool is not configured. The EC2 bind-mount setting is not evidence that persistent AWS storage is attached.

## 7. Conclusion

Milestone B evidence demonstrates a healthy local Flask/PostgreSQL Compose deployment and a visible task create-update-list-refresh workflow. The AWS screenshots document the VPC, subnet routing, EC2, Security Group, and Internet Gateway at capture time. Current AWS endpoint reachability and deployed storage remain unverified, so no claim of a live AWS application is made.
