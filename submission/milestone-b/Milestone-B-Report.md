# Student Study Planner — Milestone B Technical Checkpoint

CSE363 Cloud Computing Project · Milestone B (Week 13) · Updated 2026-12-18

## 1. Project overview and scope

Milestone B is the Week 13 technical checkpoint for the Student Study Planner, a Flask/PostgreSQL task-management application for university students. This package demonstrates (1) a locally runnable multi-container application, (2) a task-management vertical slice, (3) the AWS EC2/VPC setup, and (4) the application deployed and running on the EC2 instance with the same Docker Compose stack. Remaining restrictions and risks are listed in Section 7.

## 2. Local application architecture

The application uses Flask, server-rendered Jinja templates, SQLAlchemy, and PostgreSQL. In the local Docker Compose setup, the browser connects to the host listener at `127.0.0.1:5000`, which forwards to the Flask/Gunicorn `web` service on port 8000. The web service connects to PostgreSQL at `db:5432` over the internal Compose network. PostgreSQL has no published host port and stores data in the `postgres_data` named volume. Both services have health checks and `restart: unless-stopped`; `web` starts only after the `db` health check passes.

**Figure 1.** Milestone B architecture diagram: `evidence/04-architecture/milestone-b-architecture.png` (editable source: `milestone-b-architecture.dot`).

## 3. Docker Compose verification

The recorded local checks are in `evidence/02-application-workflow/vertical-slice-verification.txt`. Results recorded on 2026-12-13:

| Check | Result |
|---|---|
| `docker compose config --quiet` | Exit 0 |
| `docker compose build` | Exit 0; web image built |
| `docker compose ps` | `web` and `db` running and healthy |
| PostgreSQL port and data | `5432/tcp` not published; named volume mounted at `/var/lib/postgresql/data` |
| `GET /health` | HTTP 200; database connected |
| `GET /tasks` and `GET /tasks/5` | HTTP 200 |
| `python -m pytest -q` | 30 passed in 0.95s |

The screenshot `evidence/01-local-docker/05-compose-services.png` shows both Compose services running and healthy (`docker compose ps`). Screenshots `01-task-created.png` to `04-task-persisted-after-refresh.png` in the same folder show the task persisting after a page refresh.

The pytest fixtures use in-memory SQLite. The successful task GET requests above were run against the running Compose application and are the PostgreSQL-backed retrieval check; they do not establish that the test suite itself integrates with PostgreSQL.

### Docker image design

The `Dockerfile` is student-authored and uses `python:3.12-slim`. It copies `requirements.txt` first so the dependency layer is cached between code changes, and it runs the application as a non-root `app` user with Gunicorn. A `.dockerignore` limits the build context, and `.env.example` documents the required variables without secrets.

## 4. Application vertical slice

The workflow screenshots (`evidence/02-application-workflow/`) show task creation, task update, and the task list. The recorded verification additionally shows a successful fresh retrieval of `/tasks/5` from the running Compose application and confirms that the updated task title was present in the response.

## 5. AWS EC2/VPC setup evidence

The following screenshots (`evidence/03-aws-infrastructure/`) document AWS console views at capture time:

| Screenshot | What it shows |
|---|---|
| `01-vpc-details.png` | Custom VPC, CIDR `10.20.0.0/16` |
| `02-subnets-and-routes.(public).png` | Public subnet `10.20.1.0/24` with a default route (`0.0.0.0/0`) to an Internet Gateway |
| `02-subnets-and-routes(private).png` | Private subnet `10.20.2.0/24` with a local-only route (no route to the Internet Gateway) |
| `03-ec2-instance-details.png` | EC2 instance in the running state |
| `04-security-group-inbound-rules.png` | HTTP on TCP/80 and restricted SSH sources; no PostgreSQL TCP/5432 ingress rule |
| `05-internet-gateway.png` | Internet Gateway attached to the custom VPC |

Design summary: the EC2 instance (Linux, `t3.small`, `us-east-1a`) sits in the public subnet and runs the whole Compose stack. The private subnet is created and documented as the placement for internal-tier resources; it hosts no workload and no NAT Gateway is used, as allowed by the project specification.

## 6. Deployment on EC2

The application was deployed to the EC2 instance and runs there with Docker Compose, not only locally. The deployment uses the base `compose.yaml` plus the EC2 override `compose.ec2.yaml`:

- The `web` service is published on EC2 host port 80 (reachable through the Security Group HTTP rule); the PostgreSQL port stays unpublished.
- The database directory is bind-mounted from the separately attached EBS data volume instead of the local named volume, using the `EBS_DATA_DIR` variable.
- The instance uses the pre-provisioned lab instance profile; no AWS access keys are stored in the repository or the images.
- Server bootstrap: install Docker Engine, the Compose plugin and Git; clone the repository; create `.env` from `.env.example`; then run:

```
docker compose -f compose.yaml -f compose.ec2.yaml up -d --build
docker compose -f compose.yaml -f compose.ec2.yaml ps
curl -i http://127.0.0.1/health
```

The public IPv4 address changes after an EC2 stop/start, so the endpoint is checked using the instance's current address (`http://<current-public-ip>/tasks` and `/health`). Deployment evidence for this section (browser view of the public endpoint, `docker compose ps` on the instance, and `/health` returning HTTP 200) is stored in `evidence/05-ec2-deployment/`.

## 7. Remaining access restrictions and technical risks

**Current restrictions and risks**

| Area | Status / risk |
|---|---|
| Authentication | No application-level authentication or CSRF protection; anyone who can reach the application can view and modify tasks. Acceptable for an MVP, documented as a limitation. |
| Transport | The public endpoint is HTTP only (port 80, open to `0.0.0.0/0`); no HTTPS or reverse proxy. |
| Public IP | Dynamic after stop/start; no Elastic IP is used (it needs instructor approval and can be chargeable). |
| Database isolation | Port 5432 is unpublished in Compose and has no Security Group rule. The private subnet is empty, so it adds no isolation beyond documentation without a workload placed in it. |
| Availability | Single instance, single Availability Zone; Compose restart policy and health checks cover container failures only. |
| Lab sessions | The Learner Lab stops EC2 instances at the end of each session (up to 4 hours); EBS and S3 data persist, but the environment must be restarted and the new IP recorded. |
| Testing | Automated tests use SQLite and a fake S3 client, so PostgreSQL- and AWS-specific behaviour is covered by manual checks only. |

**Completed beyond the Milestone B scope (documented in `submission/milestone-c/`)**

- IAM: permission matrix for the lab role (`evidence/03-r3-iam/MC-R3-06-permission-matrix.md`); a policy-simulator `ImplicitDeny` result is recorded.
- EBS: separate 20 GiB gp3 data volume mounted at `/mnt/study-data` and used for the PostgreSQL data; snapshot and restore performed by the team.
- S3: private bucket with versioning enabled and Block Public Access on; attachments are served through short-lived presigned URLs.
- AWS CLI: read-only inventory script `scripts/aws/inspect-resources.sh`.
- Research and cost: three design decisions with a measurement summary (`research/`) and an estimated cost analysis (`evidence/08-r8-operations/MC-R8-11-cost-estimate.md`).

**Still open for Milestone C**

- A real denied API call from the instance (for example `aws iam create-user` returning AccessDenied), in addition to the policy-simulator result.
- Execution of the cleanup checklist; it is currently written but not tested.
- Individual contribution log and AI-assistance declaration, confirmed per team member.
- Final report polish and live-demo preparation (fresh presigned URL and the current public IP on the day).

## 8. Requirement-to-evidence summary and conclusion

| Milestone B checkpoint area | Evidence | Status |
|---|---|---|
| Local multi-container application | `Dockerfile`, `compose.yaml`, Compose verification results, `05-compose-services.png` | Verified locally |
| Dockerfile and Compose configuration | Included runtime files and successful configuration/build checks | Verified locally |
| Task workflow and retrieval | Workflow screenshots; Compose-backed task GET results | Demonstrated locally |
| EC2/VPC setup | Six AWS console screenshots | Evidenced |
| Deployment on EC2 | `compose.ec2.yaml`, `evidence/05-ec2-deployment/` | Deployed on EC2 |
| Access restrictions and risks | Section 7 | Documented |

Milestone B demonstrates a working Flask/PostgreSQL Compose stack, a task workflow with successful retrieval, a custom VPC with public and private subnets, and the same stack deployed on an EC2 instance. Items that go beyond Milestone B are already documented in the Milestone C folder, and the open items are listed in Section 7.
