# Bonus Deployment Architecture — HTTPS, AI Assistant, and Remote MCP

**Branch:** `bonus/ai-agent-mcp`  
**Deployment URL:** https://studyplanner-ai.duckdns.org  
**Status:** Updated 2026-12-19 from owner-provided deployment and integration-test results. The reverse-proxy configuration is tracked in the repository as `Caddyfile` and `compose.ec2.yaml`; Flask's trusted-proxy handling is opt-in through `TRUST_PROXY=true`. This is the bonus deployment view; the Milestone C AWS diagram remains a historical point-in-time record and is intentionally unchanged.

## Architecture

```mermaid
flowchart TB
    Student[Student browser]
    Codex[External Codex client]
    Claude[External Claude client]
    Domain[DuckDNS domain\nHTTPS / TLS]
    Caddy[Caddy reverse proxy\nHTTP to HTTPS redirect\nLet's Encrypt certificate]
    Web[Flask + Gunicorn web service\nLogin / task UI / Gemini assistant]
    MCP[MCP service\nStreamable HTTP\nBearer-token authentication]
    Service[Shared Task Service Layer\nValidation + ownership checks]
    DB[(PostgreSQL)]
    EBS[(Attached EBS data volume)]

    Student -->|HTTPS| Domain
    Codex -->|HTTPS + Bearer token| Domain
    Claude -->|HTTPS + Bearer token| Domain
    Domain --> Caddy
    Caddy -->|/ and web routes| Web
    Caddy -->|/mcp| MCP
    Web -->|temporary user-scoped MCP token| MCP
    Web -->|task create / edit / status| Service
    MCP -->|list / create / update tools| Service
    Service -->|SQLAlchemy| DB
    DB -->|persistent data directory| EBS
```

## Request paths

- **Website:** browser → `https://studyplanner-ai.duckdns.org` → Caddy → Flask/Gunicorn.
- **Website AI assistant:** authenticated browser request → Flask `POST /api/assistant/chat` → Gemini; the backend creates a temporary user-scoped MCP token and invokes MCP tools without exposing that token to browser JavaScript.
- **External MCP clients:** Codex and Claude → `https://studyplanner-ai.duckdns.org/mcp` → Caddy → MCP service. Each client supplies a bearer token through its own secret/environment configuration.
- **MCP tools:** `list_tasks`, `create_task`, and `update_task`. The MCP service derives the student identity from the validated token and calls the shared Task Service Layer. The web task-create/edit/status routes use the same service, which centralizes validation and user-scoped task ownership checks. MCP tools do not query or mutate ORM models directly.
- **Persistence:** web and MCP share PostgreSQL on the private Compose network. PostgreSQL and MCP are not published as direct host ports; Caddy is the public entry point on ports 80/443. PostgreSQL data is mounted from the attached EBS data volume.

## Verified deployment behavior

- HTTPS login endpoint returned HTTP 200.
- HTTP requests redirect to HTTPS (HTTP 308).
- Session cookie was observed with `Secure`, `HttpOnly`, and `SameSite=Lax`.
- An invalid bearer token sent to `/mcp` was rejected with HTTP 401.
- External Codex successfully used all three MCP tools: list, create, and update tasks.
- External Claude successfully used all three MCP tools: list, create, and update tasks. The create/update flow was verified on task ID 5, then confirmed through a fresh task listing.

## Security notes and limits

- Never commit, screenshot, or share bearer tokens, Gemini keys, database credentials, or the server's `.env`.
- The MCP service is routed through the HTTPS reverse proxy; do not publish its internal container port or PostgreSQL port directly.
- Caddy manages the public TLS certificate and HTTP-to-HTTPS redirect.
- This diagram documents the bonus branch's current logical request paths. It is not an independent AWS inventory, penetration test, or proof of high availability.
