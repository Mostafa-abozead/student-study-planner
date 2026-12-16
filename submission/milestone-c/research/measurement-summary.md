# Measurement summary — Docker build caching

**Source evidence:** `submission/milestone-c/evidence/06-r6-docker/MC-R6-01-docker-build-measurement.txt` (captured 2026-12-16; reviewed; not independently re-run during documentation).

| Item | Recorded value | Classification |
|---|---|---|
| Command | `docker compose build web` (from repository root) | Measured (timing tool recorded in source) |
| First timed build | 303.49 s | Measured in one session |
| First-build dependency layer (`pip install`) | 295.0 s, ran fresh | Measured in captured BuildKit log |
| Unchanged second build | 1.99 s; all Dockerfile steps reported `CACHED` | Measured in same session |
| Resulting web image | `sha256:6bf14be1d12d1c8bdfd483d898ce68fa56498675f97a9ad286151047ecfb99fc`, 320,361,607 bytes (305.52 MiB), `linux/amd64` | Measured via `docker image inspect` |
| Non-root runtime user | `uid=999(app) gid=999(app)` | Captured in `MC-R6-03-non-root-user.png` |

**Required wording for all report/defence use:** this was an **initial timed build versus an unchanged cached rebuild**, not a cold-cache benchmark. The first timed build was already partially cached (`WORKDIR /app` was `CACHED`), an earlier image existed locally, no `--no-cache` baseline was measured, and network download speed (reported around 0.4–0.5 MB/s for the largest wheels) was not controlled. The dependency installation layer did run fresh in the first timed build and was reused in the second.

**What it supports:** dependency-layer caching as a real, measured improvement for unchanged rebuilds; the `requirements.txt`-before-source ordering in the Dockerfile is consistent with that observation.

**What it does not support:** a guaranteed speedup under all conditions, a comparison against another base image, or a cold-cache image-build benchmark. No image-size comparison against an alternative was captured.
