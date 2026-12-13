# Milestone B evidence index

This index covers the evidence included with the Milestone B checkpoint package. The AWS images are preserved as original screenshot files; their hashes below identify the copies included in the archive.

## Local Docker and application workflow

| Evidence | What it supports |
|---|---|
| [05-compose-services.png](evidence/01-local-docker/05-compose-services.png) | Compose `web` and `db` service state |
| [01-task-created.png](evidence/02-application-workflow/01-task-created.png) | Task creation in the application |
| [02-task-updated.png](evidence/02-application-workflow/02-task-updated.png) | Task update in the application |
| [03-task-visible-in-list.png](evidence/02-application-workflow/03-task-visible-in-list.png) | Task list view |
| [vertical-slice-verification.txt](evidence/02-application-workflow/vertical-slice-verification.txt) | Recorded Compose configuration/build, service health, persistence, HTTP and pytest results |

## AWS console screenshots

Screenshots are point-in-time evidence and do not establish current AWS resource state or application reachability.

| Screenshot | SHA-256 |
|---|---|
| [01-vpc-details.png](evidence/03-aws-infrastructure/01-vpc-details.png) | `96396824de7cbdcc877d608946090e7ecae40d5a43dd8c337749a3bfe0f5ce12` |
| [02-subnets-and-routes(private).png](<evidence/03-aws-infrastructure/02-subnets-and-routes(private).png>) | `1e904dff64a36d772e54dbaf198f92101839550679dd4c7fe8c31190e33dc594` |
| [02-subnets-and-routes.(public).png](<evidence/03-aws-infrastructure/02-subnets-and-routes.(public).png>) | `1f7fb93a085f2a25382520bee8510dfd1b301cb4de4e1b588e410aca7370167f` |
| [03-ec2-instance-details.png](evidence/03-aws-infrastructure/03-ec2-instance-details.png) | `62c4a872c01e5c9291932afb2a39632456ca0470a05b605f9d3a1057134e224c` |
| [04-security-group-inbound-rules.png](evidence/03-aws-infrastructure/04-security-group-inbound-rules.png) | `9d989771c2a9f9f06d92433a7df6f6060294ef320dca664365ea9bd8195cae06` |
| [05-internet-gateway.png](evidence/03-aws-infrastructure/05-internet-gateway.png) | `88037186bb62fceed9ef32b66f4547585873883416596ab8dcb7007782986b48` |

## Architecture

- [milestone-b-architecture.png](evidence/04-architecture/milestone-b-architecture.png) — current Milestone B diagram, with local architecture and AWS screenshot evidence separated.
- [milestone-b-architecture.dot](evidence/04-architecture/milestone-b-architecture.dot) — editable Graphviz source for that diagram.

## Package contents

The archive also includes this index, the [Milestone B report](Milestone-B-Report.md) and its PDF, a package-specific [README](README.md), the Flask application source, tests, and the Docker/Compose runtime files required to build and run the local stack. Its `.env.example` contains only safe local Compose placeholders. The archive excludes local secrets/configuration, caches, databases, historical archives, and unrelated Milestone C material.
