# Student Study Planner
## CSE363 Cloud Computing | Milestone A Proposal

### Project overview
Student Study Planner is a lightweight web application that helps university students organize academic work. It will let students create tasks, track deadlines and progress, and attach study documents.

### Problem and intended users
Assignments, exam dates, and study reminders are often stored in separate notes, calendars, and messaging apps. This makes upcoming work difficult to track. The application will give university students one place to save and retrieve academic tasks. The demonstration will use synthetic data.

### Main user workflows
1. **Create and update tasks:** Enter title, course, description, due date, and priority. Edit a task or change its status to `To Do`, `In Progress`, or `Completed`.
2. **Browse and retrieve tasks:** View saved tasks and filter by course, due date, priority, or status. Open or download an attached study document.

### Proposed technology
| Technology | Purpose |
|---|---|
| Python, Flask, Jinja2 | Server-rendered web application |
| PostgreSQL | Store tasks and study-document metadata |
| Docker, Docker Compose | Run Flask and PostgreSQL as two cooperating services |
| AWS EC2 | Host both containers on one Linux instance |
| AWS VPC | Separate public and private subnets |
| AWS EBS | Persist PostgreSQL data on a separate gp3 volume |
| AWS S3 | Store private, versioned study documents |
| IAM / AWS Academy LabRole | Provide S3 access without embedded credentials |

### Initial AWS plan
The proposed deployment uses one Linux EC2 instance in the public subnet of a custom VPC. Docker Compose will run Flask and PostgreSQL on the instance. Flask will connect to PostgreSQL on `db:5432` through the internal Compose network. PostgreSQL port 5432 will not be published to the EC2 host or opened in the EC2 Security Group.

A separate EBS gp3 volume in the same Availability Zone will hold PostgreSQL data. Flask will access a private S3 bucket over HTTPS using the EC2 instance profile or permitted AWS Academy LabRole. The bucket will enable Block Public Access and versioning.

The VPC public route table will use an Internet Gateway. The private subnet route table will have no Internet Gateway route, and no NAT Gateway is planned. The private subnet will not host the baseline Compose stack.

### Preliminary cost and risks
The following is a **provisional public-list-price estimate**, not an AWS Academy bill. It assumes `us-east-1`, 730 EC2 hours, `t3.small`, 8 GiB root storage, 20 GiB data storage, 20 GiB snapshot storage, 5 GiB S3 Standard storage, and one public IPv4 address.

| Assumption | Provisional monthly cost |
|---|---:|
| EC2 t3.small | about USD 15.18 |
| gp3 root and data volumes | about USD 2.24 |
| 20 GiB standard snapshot | about USD 1.00 |
| 5 GiB S3 Standard | about USD 0.12 |
| One public IPv4 address | about USD 3.65 |
| **Estimated total** | **about USD 22.19** |

Exclusions include request charges, data transfer out, taxes, and surplus CPU-credit charges. AWS Academy limits, credits, region, and actual resource sizes must be confirmed before deployment.

Pricing references: [EC2 On-Demand](https://aws.amazon.com/ec2/pricing/on-demand/), [EBS](https://aws.amazon.com/ebs/pricing/), [S3](https://aws.amazon.com/s3/pricing/), and [public IPv4](https://aws.amazon.com/vpc/pricing/).

Main risks are lab restrictions or session limits, unexpected charges, data exposure, and data loss. Controls include monitoring Lab credits, stopping unused EC2 instances, keeping PostgreSQL and S3 private, creating backups, and following a cleanup checklist.

### Proposed AWS architecture
The following architecture is proposed, not deployed.

![Proposed AWS architecture](../architecture/aws-architecture.png)

### Team organization
| Member | Lead responsibility |
|---|---|
| Mostafa Abozead | Solution Architect / Researcher: requirements and architecture |
| Omar Abdou | AWS Compute & Networking: EC2, VPC, routing, and Security Groups |
| Farah Ghassan Ahmed | Identity & Storage: IAM, EBS, S3, permissions, and recovery |
| Habiba Hamada Zakaria | Docker & Deployment: Dockerfile, Compose, networking, and persistence |
| Abdelrahman Hamed | Automation & Cost: AWS CLI, monitoring, cost, and cleanup |
| Mohamed Sedeek | Testing & Documentation: tests, report, and integration |

The team will retain an individual contribution log. No AWS resources will be created in this proposal stage.
