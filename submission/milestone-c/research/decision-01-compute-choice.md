# Engineering Decision 1 — Compute platform and network placement

**Decision question:** Where should the two-service Student Study Planner stack run, and how should it be placed in the VPC?

## Alternatives

1. **Single Linux EC2 instance in the public subnet running Docker Compose.** One instance hosts both `web` and `db`; PostgreSQL is isolated by unpublished Compose port and the absence of a TCP 5432 Security Group rule. The private subnet exists as a documented internal-tier placement with no workload.
2. **EC2 application instance in the public subnet plus a second database EC2 instance in the private subnet.** This is the optional extension described in the specification. Without a NAT Gateway, the private instance must be pre-built or receive images/archives through a path such as an S3 gateway endpoint, and it needs additional bootstrapping and monitoring.
3. **Managed container service (for example, ECS with Fargate) and/or a managed database (RDS).** This removes EC2 host management but adds IAM task roles, service networking, load balancing or public IP design, and separate managed-service cost; some services may be restricted or overkill in the AWS Academy Learner Lab.

## Criteria

| Criterion | Why it matters for this MVP |
|---|---|
| Permission fit in the lab | The course environment restricts IAM creation and paid services; the solution must fit pre-provisioned `LabRole` and student credits. |
| Cost and operational burden | Only one small instance should be paid for; unnecessary managed services, NAT Gateways, and extra instances add cost and administration. |
| Security and isolation | The database port must not be reachable from the internet; network boundaries must be explainable and testable. |
| Reproducibility | The team must be able to rebuild the stack quickly from the documented repository after a lab session reset. |
| Capability fit | The application is a small, low-traffic Flask/PostgreSQL MVP; high availability and horizontal scale are not current requirements. |

## Sources

- CSE363 project specification, sections 4, 5 (R1, R2) and "AWS lab environment and known constraints" (`docs/project-specification.pdf`).
- AWS, *Amazon EC2 instance types* — <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-types.html>.
- AWS, *VPC subnets* — <https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html>.
- AWS, *IAM roles for Amazon EC2* — <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/iam-roles-for-amazon-ec2.html>.
- Docker, *Compose networking* — <https://docs.docker.com/compose/how-tos/networking/>.

## Evidence

- **Measured/observed (static repository inspection; not runtime):** `compose.yaml` defines `web` and `db` on one Compose network with PostgreSQL (`db:5432`) unpublished; `compose.ec2.yaml` publishes `web` on host port 80 and binds the EBS data directory into `db`.
- **Measured/observed (captured operator screenshots, reviewed; not independently re-run):** one EC2 instance `i-07cebb64a1b4a26b3`, `t3.small`, `us-east-1a`, running with 3/3 status checks (`MC-R1-01`, `MC-R1-02`); VPC `10.20.0.0/16`, public subnet `10.20.1.0/24`, private subnet `10.20.2.0/24`, public default route to `igw-003ea406b77452827`, private local-only route (`MC-R2-01`–`MC-R2-04`); both containers on one host and Compose network (`MC-R6-05`), PostgreSQL port unpublished (`MC-R6-02`).
- **Estimated:** Additional instance in the private subnet roughly doubles the EC2 compute line and requires extra EBS or shared storage; managed services would add separate charges and configuration not costed here. See `submission/milestone-c/evidence/08-r8-operations/MC-R8-11-cost-estimate.md`.
- **Opinion:** For a course MVP with short lab sessions and a small dataset, a single-instance Compose deployment is easier to reproduce and defend than a multi-tier managed deployment.

## Choice and justification

Choose **alternative 1**: one Linux `t3.small` EC2 instance in the public subnet running Docker Compose, with the private subnet created and documented as the future internal tier but left empty. It satisfies the specification's core single-EC2 design, keeps the database off the public network at the container and Security Group layers, uses the pre-provisioned instance role, and remains easy to rebuild. A two-instance private-database topology adds networking and bootstrapping complexity without adding a required capability, and a managed service is not deployed or evidenced in this repository.

## Limitations

- A single instance is a single point of failure; `restart: unless-stopped` does not survive EC2 host failure or lab session reset, and the public IPv4 address can change after stop/start.
- The private subnet currently adds design completeness and a future placement option, not active runtime isolation; the database container shares the public-subnet host with the web container.
- If the project needed high availability, zero-downtime deployments, or strict separation of tiers, a two-instance private-subnet design or a managed service would be reconsidered.
