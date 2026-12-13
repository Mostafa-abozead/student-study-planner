# Student Study Planner — Milestone B

This package is the Week 13 technical checkpoint. It contains the local Flask/PostgreSQL application, its Docker Compose setup, vertical-slice evidence, AWS EC2/VPC screenshots, and the checkpoint report. The AWS screenshots document console state at capture time; they do not prove that the application is deployed or reachable on EC2.

## Run locally

Requirements: Docker with the Compose plugin.

1. Copy `.env.example` to `.env` and replace the database password with your own private URL-safe value. Do not share or package `.env`.
2. From this directory, run:

   ```sh
   docker compose config --quiet
   docker compose build
   docker compose up -d
   docker compose ps
   ```

3. Open `http://127.0.0.1:5000/tasks`. Check `http://127.0.0.1:5000/health` for service health.

The database is reachable only on the internal Compose network; port 5432 is not published to the host. PostgreSQL data persists in the `postgres_data` named volume. Use `docker compose down` to stop the stack without removing that volume.

## Run tests

With Python 3.12:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
```

The test fixtures use in-memory SQLite; they are not a PostgreSQL integration test. The recorded Compose verification and task retrieval results are in [vertical-slice-verification.txt](evidence/02-application-workflow/vertical-slice-verification.txt).

## Checkpoint materials

- [Milestone B report](Milestone-B-Report.md) and [PDF](Milestone-B-Report.pdf)
- [Evidence index](evidence-index.md)
- [Current Milestone B architecture diagram](evidence/04-architecture/milestone-b-architecture.png) and [editable DOT source](evidence/04-architecture/milestone-b-architecture.dot)
