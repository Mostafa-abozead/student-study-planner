# Engineering Decision 3 — Container image and runtime build design

**Decision question:** How should the Flask `web` image be built and run to balance security, build time, image size, and maintainability?

## Alternatives

1. **`python:3.12-slim` base, requirements-first dependency layer, non-root `app` user, Gunicorn runtime.** `COPY requirements.txt` and `pip install` happen before copying application source, so source-only changes do not invalidate the dependency layer. The container switches to a non-root user before the runtime command.
2. **Full `python:3.12` Debian base with a single copy/install step and default root user.** This is simpler to write and has many preinstalled build tools, but produces a larger image, includes unnecessary packages, runs the web process as root, and loses Docker layer caching for dependency installs whenever application files change.
3. **Multi-stage or distroless image with a separately built virtualenv.** This can reduce runtime contents and attack surface, but requires extra build stages, careful native-wheel compatibility for packages such as psycopg, and more maintenance effort for a small coursework application.

## Criteria

| Criterion | Why it matters for this MVP |
|---|---|
| Build time and caching | Routine source edits should not redownload Python dependencies. |
| Security | The web process should not run as root and the image should avoid unnecessary tooling. |
| Image size | Smaller images transfer and start faster on a small EC2 instance with modest network bandwidth. |
| Reproducibility | Dependencies are pinned in `requirements.txt` and the base image and build file are committed. |
| Maintainability | The Dockerfile should remain short and understandable for demonstration and defense. |

## Sources

- Docker, *Building best practices* — <https://docs.docker.com/build/building/best-practices/>.
- Docker, *Dockerfile reference* — <https://docs.docker.com/reference/dockerfile/>.
- AWS, *Amazon EC2 instance types* (network and instance sizing context) — <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-types.html>.
- CSE363 project specification, R6 (`docs/project-specification.pdf`).

## Evidence

- **Measured (`MC-R6-01-docker-build-measurement.txt`, captured 2026-12-16, reviewed):** first timed `docker compose build web` took **303.49 s**, with the dependency `pip install` layer running fresh for **295.0 s**; repeating the unchanged build immediately afterward took **1.99 s** and BuildKit reported all six layer/content Dockerfile steps `CACHED` (base-image metadata lookup 1.2 s). Derived from those measured values: **301.50 s** less elapsed time (about **152.5×** lower elapsed time / **99.34%** reduction) in this session. Resulting image ID `sha256:6bf14be1d12d1c8bdfd483d898ce68fa56498675f97a9ad286151047ecfb99fc`, size **320,361,607 bytes** (305.52 MiB / 320.36 MB, `linux/amd64`). The measurement explicitly labels the first build **not** a cold-cache controlled benchmark and notes that an earlier image/cache already existed and no `--no-cache` baseline was run.
- **Measured/observed (captured terminal output, reviewed; not independently re-run):** `MC-R6-03-non-root-user.png` shows `docker compose exec web id` returning `uid=999(app) gid=999(app)`.
- **Measured/observed (static repository inspection; not runtime):** `Dockerfile` uses `python:3.12-slim`, copies only `requirements.txt` before installing dependencies, creates and switches to the non-root `app` user, and runs Gunicorn with 2 workers on port 8000. `.dockerignore` excludes `.git`, `.venv`, `.env`, credentials, docs, tests, `submission/`, caches, and local data. `requirements.txt` pins Flask, Flask-SQLAlchemy, SQLAlchemy, psycopg, boto3, pytest, and Gunicorn.
- **Opinion:** The slim base plus non-root runtime is a reasonable security/size trade-off for coursework; a multi-stage distroless image would improve hardening further but is not necessary to demonstrate the required improvements.

## Choice and justification

Choose **alternative 1**. It provides the two explicit image/runtime quality improvements required by R6 — **dependency-layer caching** and **non-root execution** — while keeping the Dockerfile short. In the recorded experiment, an unchanged rebuild took 1.99 s versus 303.49 s for the first timed build that downloaded dependencies, and the running container was confirmed as non-root `app`. `.dockerignore` limits the build context and avoids sending secrets, caches, and local data to the daemon. Compared with alternative 2, the slim requirements-first image avoids root execution and unnecessary preinstalled tooling and preserves dependency-layer caching; compared with alternative 3, it avoids extra build stages and native-wheel compatibility risk for a small coursework application.

## Limitations

- The 303.49 s versus 1.99 s comparison is an observation from one local session, not a controlled cold-cache benchmark. Dependency downloads dominated the first build and network conditions were not controlled; no `--no-cache` build or source-only-change rebuild was measured.
- The evidence file's own text says the saved logs do not independently establish the exact cache-invalidation cause; the first build was already partially cached (`WORKDIR /app` was `CACHED`).
- No image-size comparison against an alternative base image was captured; 320,361,607 bytes is a single measured image size, not a proof of minimum size. A multi-stage or distroless build could be smaller. No root-versus-non-root runtime performance/security benchmark was measured.
- If dependency installation needed system build toolchains, additional packages or a multi-stage builder stage would be required; slim images omit many build tools.
