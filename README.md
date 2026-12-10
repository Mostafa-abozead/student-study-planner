# Student Study Planner

A proposed lightweight web application for university students to organize academic tasks and related study documents.

## Status

**Planning / Milestone A.** The repository currently contains the official course specification, the Milestone A proposal, and the proposed AWS architecture. Application code, tests, containers, and AWS resources have not been created. The proposal and architecture are proposed designs; they are not claims of instructor approval or deployment.

## Planned MVP

- Create and update tasks with a title, course, description, due date, priority, and status.
- Browse and filter saved tasks by course, due date, priority, or status.
- Attach study documents to tasks.

## Planned technology

Python, Flask, server-rendered Jinja2 templates, PostgreSQL, Docker, Docker Compose, and AWS EC2, VPC, Security Groups, IAM, EBS, S3, and CLI.

## Repository

```text
.
├── AGENTS.md
├── README.md
├── .gitignore
└── docs/
    ├── project-specification.pdf
    ├── proposal/
    │   ├── proposal.md
    │   └── proposal.pdf
    └── architecture/
        ├── aws-architecture.dot
        └── aws-architecture.png
```

## Project documents

- [Official course project specification](docs/project-specification.pdf)
- [Milestone A proposal — editable source](docs/proposal/proposal.md)
- [Milestone A proposal — final two-page PDF](docs/proposal/proposal.pdf)
- [Proposed AWS architecture — PNG](docs/architecture/aws-architecture.png)
- [Proposed AWS architecture — editable DOT source](docs/architecture/aws-architecture.dot)

`proposal.md` is the editable proposal source; `proposal.pdf` is its final two-page rendering. The architecture diagram is proposed, not deployed.

Milestones B and C will add the Flask application, Docker and Compose files, tests, AWS evidence, and the final report when that work begins. No empty placeholders are kept for future work.
