# Student Study Planner — Milestone B Technical Checkpoint

## 1. Project overview and scope

Milestone B is the Week 13 technical checkpoint for the Student Study Planner. This package demonstrates a locally runnable multi-container application, a task-management vertical slice, and screenshot evidence of EC2/VPC setup. It is not a claim of a live AWS application deployment.

## 2. Local application architecture

The application uses Flask, server-rendered Jinja templates, SQLAlchemy, and PostgreSQL. In the local Docker Compose setup, the browser connects to the host listener at `127.0.0.1:5000`, which forwards to the Flask/Gunicorn `web` service on port 8000. The web service connects to PostgreSQL at `db:5432` over the internal Compose network. PostgreSQL has no published host port and stores data in the `postgres_data` named volume. Both services have health checks.

**Figure 1.** [Milestone B architecture diagram](evidence/04-architecture/milestone-b-architecture.png), with the locally verified application and AWS screenshot evidence shown in separate areas.

## 3. Docker Compose verification

The recorded local checks are in [vertical-slice-verification.txt](evidence/02-application-workflow/vertical-slice-verification.txt). Results recorded on 2026-12-13:

| Check | Result |
|---|---|
| `docker compose config --quiet` | Exit 0 |
| `docker compose build` | Exit 0; web image built |
| `docker compose ps` | `web` and `db` running and healthy |
| PostgreSQL port and data | `5432/tcp` not published; named volume mounted at `/var/lib/postgresql/data` |
| `GET /health` | HTTP 200; database connected |
| `GET /tasks` and `GET /tasks/5` | HTTP 200 |
| `source .venv/bin/activate && python -m pytest -q` | 30 passed in 0.95s |

The pytest fixtures use in-memory SQLite. The successful task GET requests above were against the running Compose application and are the PostgreSQL-backed retrieval check; they do not establish that the test suite itself integrates with PostgreSQL.

## 4. Application vertical slice

The canonical workflow screenshots show task creation, task update, and the task list. The [recorded verification](evidence/02-application-workflow/vertical-slice-verification.txt) additionally shows a successful fresh retrieval of `/tasks/5` from the running Compose application and confirms that the updated task title was present in the response.

## 5. AWS EC2/VPC setup evidence

The following original screenshots document AWS console views at capture time:

- [VPC details](evidence/03-aws-infrastructure/01-vpc-details.png) show the custom VPC CIDR `10.20.0.0/16`.
- [Public subnet and routes](<evidence/03-aws-infrastructure/02-subnets-and-routes.(public).png>) show subnet `10.20.1.0/24` and a default route to an Internet Gateway.
- [Private subnet and routes](<evidence/03-aws-infrastructure/02-subnets-and-routes(private).png>) show subnet `10.20.2.0/24` and its local route.
- [EC2 instance details](evidence/03-aws-infrastructure/03-ec2-instance-details.png) show an instance in the running state.
- [Security Group inbound rules](evidence/03-aws-infrastructure/04-security-group-inbound-rules.png) show HTTP on TCP/80 and restricted SSH sources; no PostgreSQL TCP/5432 ingress rule is visible.
- [Internet Gateway](evidence/03-aws-infrastructure/05-internet-gateway.png) shows the gateway attached to the custom VPC.

These are point-in-time screenshots, not a live check of current AWS resources. They do not establish that the Student Study Planner is deployed on EC2, that an application endpoint is reachable, or that a persistent data service is attached to the instance.

## 6. Access restrictions and technical risks

The local database port is internal to Compose, while the local web listener is bound to `127.0.0.1`. The application has no application-level authentication. The AWS screenshot shows HTTP/80 ingress and restricted SSH sources; HTTPS is not established by the available evidence. No current AWS endpoint check is available. The automated test database uses SQLite, so PostgreSQL-specific behavior is not covered by those tests.

## 7. Requirement-to-evidence summary and conclusion

| Milestone B checkpoint area | Evidence | Status |
|---|---|---|
| Local multi-container application | `Dockerfile`, `compose.yaml`, Compose verification results | Verified locally |
| Dockerfile and Compose configuration | Included runtime files and successful configuration/build checks | Verified locally |
| Task workflow and retrieval | Three workflow screenshots; fresh Compose-backed task GET results | Demonstrated locally |
| EC2/VPC setup | Six AWS console screenshots | Screenshot evidence only |
| Access restrictions and risks | Compose port/persistence checks and limitations documented above | Documented; AWS deployment not verified |

Milestone B demonstrates a working local Flask/PostgreSQL Compose stack, a task workflow with successful retrieval, and a separately documented AWS network/instance setup. The evidence does not establish a deployed or reachable AWS application.
