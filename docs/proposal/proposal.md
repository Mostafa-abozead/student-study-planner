# Student Study Planner
## CSE363 Cloud Computing | Milestone A Proposal

### Problem statement and intended users
**Problem.** Assignments, exam dates, and study reminders are often spread across notes, calendars, and messaging apps, so upcoming work is difficult to track. Student Study Planner gives university students one place to save and retrieve academic tasks. The proposed application is a lightweight planner for creating tasks, tracking deadlines and progress, and attaching study documents.

**Intended users.** University students who want to organize coursework, deadlines, and study documents. The demonstration will use synthetic data and does not require sensitive personal information.

### Two key user workflows
| Workflow | Description |
|---|---|
| **Create and update a task** | Enter a title, course, description, due date, and priority. Edit the task or change its status between `To Do`, `In Progress`, and `Completed`. |
| **Browse and retrieve tasks** | View saved tasks, filter by course, due date, priority, or status, and open or download an attached study document. |

### Proposed technology
| Technology | Purpose |
|---|---|
| Python, Flask, Jinja2 | Server-rendered web application |
| PostgreSQL | Task data and study-document metadata |
| Docker, Docker Compose | Run Flask and PostgreSQL as two cooperating services |
| AWS EC2 and VPC | Host both containers on one Linux instance in a custom public subnet |
| AWS EBS and S3 | Persist PostgreSQL data and store private, versioned study documents |
| IAM / AWS Academy LabRole | Role-authorized S3 access without embedded credentials |

### Initial AWS plan
One Linux EC2 instance in the public subnet of a custom VPC will run Flask and PostgreSQL as two Docker Compose services. Flask will connect to PostgreSQL on `db:5432` over the internal Compose network. Port 5432 will not be published to the EC2 host, and the EC2 Security Group will have no 5432 inbound rule. The Security Group will allow HTTP 80 for the application and SSH 22 only from an approved CIDR.

The public subnet route table will send `0.0.0.0/0` to an Internet Gateway. The private subnet will have no Internet Gateway route and no NAT Gateway, and it will host no baseline workload.

A separate EBS gp3 volume in the EC2 Availability Zone will hold PostgreSQL data. Study documents will go in a private S3 bucket with Block Public Access and versioning enabled. Flask will use the EC2 instance profile or the permitted AWS Academy LabRole; no access keys will be embedded.

### Preliminary cost and risk estimate
Provisional public-list-price estimate for `us-east-1`, 730 EC2 hours, one `t3.small`, 8 GiB root + 20 GiB gp3 data, 20 GiB snapshot, 5 GiB S3 Standard, and one public IPv4. This is not an AWS Academy bill.

| Assumption | Provisional monthly cost |
|---|---:|
| EC2 `t3.small`, 730 hours | about USD 15.18 |
| 8 GiB root + 20 GiB gp3 data | about USD 2.24 |
| 20 GiB standard snapshot | about USD 1.00 |
| 5 GiB S3 Standard | about USD 0.12 |
| One public IPv4 address | about USD 3.65 |
| **Estimated total** | **about USD 22.19** |

Excludes request charges, data transfer out, taxes, and surplus CPU-credit charges. AWS Academy limits, credits, region, and actual resource sizes must be confirmed before deployment. Pricing references: [EC2 On-Demand](https://aws.amazon.com/ec2/pricing/on-demand/), [EBS](https://aws.amazon.com/ebs/pricing/), [S3](https://aws.amazon.com/s3/pricing/), and [public IPv4](https://aws.amazon.com/vpc/pricing/).

Main risks: lab restrictions or session limits, unexpected charges, data exposure, and data loss. Controls: monitor Lab credits, stop unused EC2 instances, keep PostgreSQL and S3 private, retain backups, and follow a cleanup checklist.

HTTP 80 is the initial demonstration port; HTTPS 443 may be added if approved. Authentication, payments, notifications, microservices, Kubernetes, and complex frontend frameworks are outside the MVP. No AWS resources are created at this stage.

### Proposed AWS architecture
![Proposed AWS architecture. This design has not been deployed.](../architecture/aws-architecture.png)

### Team organization
| Member | Lead responsibility |
|---|---|
| Mostafa Abozead | Solution Architect / Researcher: requirements, alternatives, architecture, and integration review |
| Omar Abdou | AWS Compute & Networking: EC2, VPC, routing, and Security Groups |
| Farah Ghassan Ahmed | Identity & Storage: IAM, EBS, S3, permissions, and recovery |
| Habiba Hamada Zakaria | Docker & Deployment: Dockerfile, Compose, networking, and persistence |
| Abdelrahman Hamed | Automation & Cost: AWS CLI, monitoring, cost, and cleanup |
| Mohamed Sedeek | Testing & Documentation: tests, report, and integration |

The team will maintain an individual contribution log with member, task, date, and evidence.
