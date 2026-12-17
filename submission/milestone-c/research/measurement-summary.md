# Docker experiment — image/runtime improvements and measured build comparison

**Source evidence:** `submission/milestone-c/evidence/06-r6-docker/MC-R6-01-docker-build-measurement.txt` (captured 2026-12-16; reviewed; not independently re-run during documentation closure or Stage 4). This summary is derived only from that captured evidence and static inspection of the current repository; no Docker command was executed to produce or verify it.

## Improvements implemented and verified in the repository

R6 requires **two image/runtime quality improvements** and one measured comparison. The two improvements chosen in [Decision 3](decision-03-build-design.md) are implemented in the current `Dockerfile` (Dockerfile, compose files, requirements.txt, app/, and run.py are unchanged from the measured commit; the final consolidation pass added only `submission/` to `.dockerignore` to exclude documentation/evidence from the build context; see below):

1. **Dependency-layer caching.** `Dockerfile` runs `COPY requirements.txt .` and `RUN pip install --no-cache-dir --disable-pip-version-check -r requirements.txt` **before** `COPY --chown=app:app app ./app` and `COPY --chown=app:app run.py .`. Docker can therefore reuse the dependency-installation layer when only application source changes. The recorded experiment demonstrates cache reuse for an **unchanged** rebuild; a separate source-only-change timing was not captured.
2. **Non-root runtime execution.** `Dockerfile` creates system user/group `app` (`groupadd --system app && useradd --system --gid app --create-home app`), copies application files with `--chown=app:app`, and switches with `USER app` before `EXPOSE 8000` and Gunicorn `CMD`. Captured runtime output shows `uid=999(app) gid=999(app)` (`MC-R6-03-non-root-user.png`). No comparative root-versus-non-root runtime benchmark was measured.

Supporting runtime configuration (not claimed as one of the two measured improvements): `compose.yaml` defines health checks for `web` and `db`, `depends_on: db: condition: service_healthy`, `restart: unless-stopped`, and an unpublished PostgreSQL port.

## Experiment scope and methodology

- **Measurement date:** 2026-12-16 (local timezone +0200), repository `/data/Projects/Web/Student-Study-Planner`.
- **Measured commit:** `9850601d737e2796aafb402b7e881d5e0eab1a69` (build inputs inspected at the time). At HEAD `f07b9c9`, a read-only `git diff --stat 9850601d..HEAD -- Dockerfile compose.yaml compose.ec2.yaml .dockerignore requirements.txt app run.py` produced no output, so the measured Dockerfile/image inputs matched that commit. The final consolidation/closure pass added only `submission/` to `.dockerignore` (working-tree change, uncommitted); `.dockerignore` already excluded docs/tests/secrets, the Dockerfile copies only `requirements.txt`, `app/`, and `run.py`, and this addition does not change any file copied into the image or the measured Dockerfile/compose/application inputs. No new Docker build was run, so no new timing is claimed.
- **Tools/environment:** Docker version 29.10.1 (build c48360f), Docker Compose v5.8.1, Docker Engine server 29.10.1, GNU `/usr/bin/time -f 'elapsed_seconds=%e'`; resulting image platform `linux/amd64`.
- **Commands timed (repository root):**
  - First build: `/usr/bin/time -f 'elapsed_seconds=%e' -o /tmp/opencode/r6_build1.time docker compose build web > /tmp/opencode/r6_build1.log 2>&1`
  - Second build (no repository files changed): `/usr/bin/time -f 'elapsed_seconds=%e' -o /tmp/opencode/r6_build2.time docker compose build web > /tmp/opencode/r6_build2.log 2>&1`
- **Baseline and comparison:** the comparison is **the first timed build in that session** against **an immediately repeated unchanged build on the same host/cache**, not a before/after Dockerfile modification and not a cold-cache benchmark. The first build was already partially cached (`WORKDIR /app` reported `CACHED`; an earlier local `student-study-planner-web:latest` image existed). The dependency `pip install` layer ran fresh in the first build; the second build reused all six layer/content Dockerfile steps and reported each `CACHED`.
- **Measured artifacts:** saved timing files and BuildKit logs recorded in `MC-R6-01` (temporary files under `/tmp/opencode`, not committed); the evidence file records their sizes and SHA-256 hashes.

## Recorded measurements and classifications

| Item | Recorded value | Classification |
|---|---|---|
| Command | `docker compose build web` (from repository root) | Method (recorded in source) |
| First timed build | 303.49 s | **Measured** (GNU `time`, one session) |
| First-build dependency layer (`pip install`) | 295.0 s, ran fresh | **Measured** (captured BuildKit log) |
| First-build `WORKDIR /app` step | `CACHED` | **Measured** (captured BuildKit log; first build partially cached) |
| Unchanged second build | 1.99 s; all six layer/content Dockerfile steps reported `CACHED` | **Measured** (GNU `time` + captured BuildKit log, same session) |
| Second-build base metadata lookup / image export | 1.2 s / 0.1 s | **Measured** (captured BuildKit log) |
| Resulting web image | `sha256:6bf14be1d12d1c8bdfd483d898ce68fa56498675f97a9ad286151047ecfb99fc`, 320,361,607 bytes (305.52 MiB / 320.36 MB decimal), `linux/amd64` | **Measured** (`docker image inspect` at evidence creation) |
| Non-root runtime user | `uid=999(app) gid=999(app)` | **Measured/observed** (captured terminal output, `MC-R6-03-non-root-user.png`) |

## Derived calculations (from the measured values only)

These are arithmetic derivations from the recorded measurements, not additional measurements:

- Elapsed-time reduction: `303.49 s - 1.99 s = 301.50 s`.
- Ratio of first timed build to unchanged rebuild: `303.49 / 1.99 ≈ 152.5×` lower elapsed time (`301.50 / 303.49 ≈ 99.34%` reduction).
- Fresh dependency-layer share of the first build: `295.0 / 303.49 ≈ 97.20%`.
- Image-size conversion: `320,361,607 bytes / 1,048,576 = 305.52 MiB` (or `320.36 MB` in decimal units; Docker displays `320MB`).

## What changed, why, and what was observed

- **Change between the timed runs:** no repository files changed; only Docker's build cache state differed. In the first timed build the dependency installation layer executed fresh (`295.0 s`); in the unchanged second build that layer and the other layer/content steps were reused from cache.
- **Why caching applies:** Docker layer reuse is keyed on each step's instruction and inputs; the requirements-first ordering keeps dependency installation independent of later application-source layers. The captured log directly shows cache hits and the fresh dependency layer.
- **Measurable effect observed in this session:** elapsed build time fell from **303.49 s** to **1.99 s** (301.50 s less) when repeating the unchanged build, with the 295.0 s dependency layer reported `CACHED`.

**Required wording for all report/defence use:** this was an **initial timed build versus an unchanged cached rebuild**, not a cold-cache benchmark. The first timed build was already partially cached (`WORKDIR /app` was `CACHED`), an earlier image existed locally, no `--no-cache` baseline was measured, and network download speed (reported around 0.4–0.5 MB/s for the largest wheels) was not controlled. The dependency installation layer did run fresh in the first timed build and was reused in the second.

## Missing or unavailable measurements and limitations

- **No cold-cache baseline:** no `--no-cache` build or pruned-cache run was captured, and the exact cache-invalidation cause for the first build is not independently established by the saved logs; a controlled cold-cache build time cannot be reported.
- **No source-change timing:** only an unchanged rebuild was measured, so the documentation does not claim a measured rebuild time after editing only `app/` or `run.py`.
- **No alternative image comparison:** no image size/build-time comparison against full `python:3.12`, multi-stage, or distroless alternatives, and no minimum-image-size claim beyond the single 320,361,607-byte artifact.
- **No comparative non-root benchmark:** `uid=999(app)` confirms the runtime user is non-root, but no root-versus-non-root performance or security measurement was captured.
- **Single session, uncontrolled network:** results come from one local session minutes apart with variable network throughput; no repeated trials, variance calculation, or controlled bandwidth measurement exists. The 303.49 s → 1.99 s observation is not a guaranteed speedup under other conditions.

**What the evidence supports:** dependency-layer caching as a real, observed improvement for unchanged rebuilds in the recorded session, and non-root execution as a verified runtime configuration. **What it does not support:** a guaranteed speedup under all conditions, a cold-cache benchmark, a source-edit rebuild measurement, or an image-size comparison against an alternative.
