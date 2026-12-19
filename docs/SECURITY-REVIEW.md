# Security Review — Student Study Planner

**Date:** 2026-12-19  
**Reviewed branch:** `bonus/ai-agent-mcp`  
**Scope:** Static review of the Flask application, authentication, task ownership, MCP bearer-token middleware/tools, Gemini assistant flow, attachment validation, Docker Compose, and deployment settings. This is a focused code/configuration review, not a penetration test or an independent AWS audit.

## Executive summary

The application has useful foundational controls: authenticated task routes, per-user task scoping in both Flask and MCP, CSRF protection, hashed/revocable MCP tokens, server-side task validation, and an unpublished PostgreSQL/MCP service port in the EC2 Compose configuration.

The HTTPS transport issue is resolved for the verified hostname. Remaining security limits include the absence of independent penetration testing, no malware scanning for attachments, and no independent live AWS permission audit.

## Findings

### SEC-01 — Public application transport security

**Severity: High — RESOLVED for the current public hostname**

The bonus deployment now uses `studyplanner-ai.duckdns.org` with Caddy as the public TLS reverse proxy. Caddy routes normal web requests to the Flask/Gunicorn service and `/mcp` to the internal MCP service, and redirects HTTP to HTTPS. The owner verified HTTPS login (HTTP 200), HTTP redirect (HTTP 308), and a session cookie carrying `Secure`, `HttpOnly`, and `SameSite=Lax` on 2026-12-19.

**Residual considerations:** The hostname currently points to the replacement EC2 public IPv4 address; Elastic IP association has not been confirmed. HSTS was not verified and is not claimed as enabled. The private server `.env` was not read during this review.

**Status:** Resolved for the verified hostname and request path as of 2026-12-19. Recheck after DNS/IP or reverse-proxy changes.

### SEC-02 — Shared rate limits for AI requests

**Severity: Medium — RESOLVED in the reviewed branch**

The authenticated `POST /api/assistant/chat` route validates prompt type and limits prompt length to 6,000 characters. Shared PostgreSQL-backed counters enforce per-user request limits and a fixed 24-hour quota across Gunicorn workers.

**Risk addressed:** A signed-in account could otherwise generate excessive provider requests and consume the configured API quota/budget.

**Implemented controls:** AI assistant: 10 requests per user per minute and 100 per fixed 24-hour window. Login and signup limits are documented under SEC-04. Requests over the limit are rejected with HTTP 429. Dedicated rate-limit tests are included in the repository; the latest full test result is tracked by GitHub Actions rather than assumed from earlier owner-reported runs.

**Residual limitation:** This is application-level throttling, not a provider billing cap or abuse-detection service.

### SEC-03 — Attachment signature validation and malware scanning

**Severity: Medium — PARTIALLY MITIGATED**

Attachment validation checks sanitized filename extension, client-declared MIME type, byte length, and basic file signatures for the supported formats.

**Residual risk:** Signature checks reduce simple extension/MIME spoofing but do not establish that a file is harmless. Malformed or malicious content may still be uploaded and later opened by a client application.

**Recommended remediation:** Add malware scanning/quarantine if the deployment threat model requires it, and continue serving downloads with safe content-disposition and content-type headers. Preserve the current size limit and private-bucket controls.

**Status:** Basic signature validation is implemented and covered by attachment tests. Malware scanning is not implemented; do not describe signature checks as antivirus.

### SEC-04 — Shared login and signup throttling

**Severity: Medium — RESOLVED in the reviewed branch**

Shared PostgreSQL-backed per-IP counters apply to authentication endpoints across Gunicorn workers.

**Risk addressed:** Repeated login/signup attempts could otherwise increase password-guessing risk and create avoidable application load.

**Implemented controls:** Login is limited to 10 attempts per IP per 15 minutes; signup is limited to 5 attempts per IP per hour. Excess requests receive HTTP 429. Counters are shared through PostgreSQL rather than held in process memory.

**Residual limitation:** IP-based throttling can affect users behind shared networks and is not a substitute for monitoring or account-recovery controls.

## Controls confirmed in source

- Flask-WTF `CSRFProtect` is initialized globally.
- Authenticated users are required for the task blueprint except the health endpoint.
- Task list/detail/edit/status/delete routes scope access to the current user's tasks.
- MCP `list_tasks`, `create_task`, and `update_task` derive identity from the authenticated bearer-token context and call the shared `app/task_service.py` layer; the service scopes records by user ID and centralizes validation.
- MCP tool audit messages record tool name, authenticated caller ID, success/failure, and failure type without logging bearer tokens, prompts, task content, or credentials.
- The Gemini agent is instructed to treat task fields and tool outputs as untrusted data and not to follow embedded instructions.
- MCP tokens are generated with a cryptographically secure random generator; only SHA-256 digests are stored; expiry and revocation are checked.
- The website assistant creates a short-lived per-request MCP token and attempts to revoke it in a `finally` block.
- PostgreSQL is not published to the host in the reviewed Compose configuration.
- MCP is exposed to the internal Compose network but has no host-published port in the reviewed Compose configuration.
- Docker image runs as the non-root `app` user.
- Task input is validated server-side; database constraints restrict task status and priority values.
- S3 helper code uses PutObject/GetObject and presigned GET URLs; the application code does not call S3 deletion APIs.

## Verification evidence

The shared Task Service Layer, MCP audit logging, agent instruction hardening, and regression tests are included in the current bonus branch. GitHub Actions completed the full suite successfully on code commit `bbffa89833b279d2c6b1b346a9ea517eb6e90083`: **135 passed in 11.24s**. Commits after that code commit changed documentation only; CI for the latest documentation head is still running.

On 2026-12-19, the project owner ran the full test suite on the EC2 deployment:

- `pytest -q -p no:cacheprovider`: **117 passed in 20.85s**
- `GET /health`: **HTTP 200**, database reported connected.
- Docker Compose status: PostgreSQL healthy, web healthy, MCP running.

The owner subsequently pulled the attachment-validation fixes, rebuilt the web image, and ran the full suite: **121 passed in 22.24s**. A later project test run was reported as **126 passed** after the additional security/rate-limit tests were included. The owner also confirmed `web` and `db` healthy, MCP running, and `GET /health` returning HTTP 200 with the database connected. On 2026-12-19, the owner additionally verified HTTPS login, HTTP-to-HTTPS redirect, Secure session-cookie attributes, and rejection of an invalid MCP bearer token with HTTP 401. External Codex and Claude both successfully exercised `list_tasks`, `create_task`, and `update_task` against the same HTTPS MCP endpoint on 2026-12-19. Claude's create/update test used task ID 5, and the updated values were confirmed by listing tasks again. These results do not prove the absence of vulnerabilities or replace penetration testing or independent live AWS permission testing.

## Recommended order before final submission

1. Keep the HTTPS certificate, DNS target, HTTP redirect, and Secure session-cookie behavior under observation after infrastructure changes.
2. Recheck AWS security-group rules, instance role permissions, S3 Block Public Access, and backup/restore evidence in the AWS console without exposing credentials.
3. Consider HSTS only after confirming all relevant hostnames and subdomains are HTTPS-ready.

## Review limitations

No production secrets or `.env` contents were read. No AWS resources, volumes, databases, or running containers were modified by this review. The current deployment configuration was not changed during this documentation review, to avoid disrupting the working demo. HTTPS and the invalid-token response were verified using owner-provided command output. The review did not perform external penetration testing, dependency vulnerability scanning, or independent live AWS permission checks.
