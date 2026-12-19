# Security Review — Student Study Planner

**Date:** 2026-12-19  
**Reviewed branch:** `bonus/ai-agent-mcp`  
**Scope:** Static review of the Flask application, authentication, task ownership, MCP bearer-token middleware/tools, Gemini assistant flow, attachment validation, Docker Compose, and deployment settings. This is a focused code/configuration review, not a penetration test or an independent AWS audit.

## Executive summary

The application has useful foundational controls: authenticated task routes, per-user task scoping in both Flask and MCP, CSRF protection, hashed/revocable MCP tokens, server-side task validation, and an unpublished PostgreSQL/MCP service port in the EC2 Compose configuration.

The following items remain before the deployment should be described as production-hardened.

## Findings

### SEC-01 — Public application is served over plain HTTP

**Severity: High**

The EC2 Compose override publishes the web container on host port 80, and the deployment URL is HTTP. There is no TLS termination or HTTPS configuration in the reviewed Compose files. The application sets `SESSION_COOKIE_SECURE` from an environment variable, while the base Compose file defaults it to `false`.

**Risk:** Login/session cookies and application traffic are not protected by transport encryption when accessed over plain HTTP. The actual value in the server's private environment file was not inspected during this review.

**Recommended remediation:**
1. Configure HTTPS using a domain and a TLS reverse proxy/load balancer with certificate renewal.
2. Redirect HTTP to HTTPS.
3. Set `SESSION_COOKIE_SECURE=true` only after HTTPS is working end-to-end.
4. Consider HSTS after HTTPS is confirmed and all relevant subdomains are ready.

**Status:** Open; requires deployment/domain configuration and owner approval. No AWS changes were made.

### SEC-02 — No application-level rate limit for AI requests

**Severity: Medium**

The authenticated `POST /api/assistant/chat` route validates prompt type and limits prompt length to 6,000 characters, but the reviewed route contains no per-user or per-IP request rate limit or daily usage quota. Each accepted request can invoke Gemini.

**Risk:** A signed-in account could generate excessive provider requests and consume the configured API quota/budget.

**Recommended remediation:** Add a shared rate limiter (not an in-memory per-process counter when running multiple workers), enforce per-user limits and a sensible daily quota, return HTTP 429 on limit exhaustion, and log usage without storing secrets or unnecessary prompt content.

**Status:** Implemented in the current branch; database-backed counters are shared across Gunicorn workers. Login: 10 attempts per IP per 15 minutes. Signup: 5 attempts per IP per hour. AI assistant: 10 requests per user per minute and 100 per fixed 24-hour window. The counters are stored in PostgreSQL and shared across Gunicorn workers. The implementation is active in the deployed branch; dedicated rate-limit tests have now been added and await the next full test run.

### SEC-03 — Attachment validation does not inspect file signatures

**Severity: Medium**

Attachment validation checks sanitized filename extension, client-declared MIME type, and byte length. It explicitly does not inspect file contents or magic bytes. A permitted extension and MIME value therefore do not prove that the uploaded bytes are actually that file type.

**Risk:** A misleading or malformed file may be accepted and later downloaded by another user or processed by a client application.

**Recommended remediation:** Verify file signatures for supported formats, consider malware scanning/quarantine where appropriate, and keep downloads as attachments with safe content-disposition and content-type headers. Preserve the current size limit and private-bucket controls.

**Status:** Implemented in the current branch with basic signature checks for supported formats. This is format validation, not malware scanning; deployment verification still required.

### SEC-04 — Login and signup have no visible throttling

**Severity: Medium**

The reviewed login and signup routes do not implement account/IP throttling or progressive delay.

**Risk:** Repeated login attempts can increase the risk of password guessing and create avoidable application load.

**Recommended remediation:** Add a shared rate limiter for login/signup, generic authentication errors, monitoring, and an appropriate recovery process. Avoid permanent account lockouts that could be abused to deny service.

**Status:** Implemented together with SEC-02 using shared per-IP counters; deployment verification still required.

## Controls confirmed in source

- Flask-WTF `CSRFProtect` is initialized globally.
- Authenticated users are required for the task blueprint except the health endpoint.
- Task list/detail/edit/status/delete routes scope access to the current user's tasks.
- MCP `list_tasks`, `create_task`, and `update_task` derive identity from the authenticated bearer-token context and scope records by user ID.
- MCP tokens are generated with a cryptographically secure random generator; only SHA-256 digests are stored; expiry and revocation are checked.
- The website assistant creates a short-lived per-request MCP token and attempts to revoke it in a `finally` block.
- PostgreSQL is not published to the host in the reviewed Compose configuration.
- MCP is exposed to the internal Compose network but has no host-published port in the reviewed Compose configuration.
- Docker image runs as the non-root `app` user.
- Task input is validated server-side; database constraints restrict task status and priority values.
- S3 helper code uses PutObject/GetObject and presigned GET URLs; the application code does not call S3 deletion APIs.

## Verification evidence

On 2026-12-19, the project owner ran the full test suite on the EC2 deployment:

- `pytest -q -p no:cacheprovider`: **117 passed in 20.85s**
- `GET /health`: **HTTP 200**, database reported connected.
- Docker Compose status: PostgreSQL healthy, web healthy, MCP running.

The owner subsequently pulled the attachment-validation fixes, rebuilt the web image, and ran the full suite: **121 passed in 22.24s**. The owner also confirmed `web` and `db` healthy, MCP running, and `GET /health` returning HTTP 200 with the database connected. Five dedicated rate-limit tests were added after this 121-test run and still need to be executed on the deployment. These results do not prove the absence of vulnerabilities or replace HTTPS or live AWS permission testing.

## Recommended order before final submission

1. Enable HTTPS and then set the session cookie's Secure flag.
2. Run the newly added rate-limit tests and the full test suite on the deployment.
3. Configure HTTPS, then enable the Secure session-cookie flag.
4. Recheck AWS security-group rules, instance role permissions, S3 Block Public Access, and backup/restore evidence in the AWS console without exposing credentials.

## Review limitations

No production secrets or `.env` contents were read. No AWS resources, volumes, databases, or running containers were modified by this review. The current public HTTP deployment was not changed, to avoid disrupting the working demo. The review did not perform external penetration testing, dependency vulnerability scanning, or independent live AWS permission checks.
