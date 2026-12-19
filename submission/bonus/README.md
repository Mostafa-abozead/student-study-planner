# Bonus Deliverables — Student Study Planner AI Agent + MCP

This folder is the submission index for the AI Agent + MCP bonus. The runnable implementation and setup instructions remain in the repository root.

## Required deliverables

| Requirement | Submitted location |
|---|---|
| Agent source code | `agent_cli.py` and related agent modules in the repository |
| MCP Server source code | `mcp_server/` |
| Dockerfile / Compose changes | `Dockerfile`, `compose.yaml`, `compose.ec2.yaml`, and `Caddyfile` |
| Environment template | `.env.example` (placeholders only; never submit the real `.env`) |
| Architecture diagram | [Bonus MCP Architecture](../../docs/BONUS-MCP-ARCHITECTURE.md) |
| Setup and deployment guide | [Root README](../../README.md) |
| Claude connector instructions | Root README → **Connect Claude and Codex** |
| Codex configuration snippet | Root README → **Connect Claude and Codex** |
| Demo video | To be added by the project owner |

## Architecture overview

The website assistant, Claude, and Codex connect to the same MCP service. Caddy provides the public HTTPS entry point and routes `/mcp` to the MCP service. The website assistant uses a temporary user-scoped token. External clients use separate bearer tokens. MCP tools call the shared task service, which validates inputs and enforces task ownership before accessing PostgreSQL.

## Final video checklist

The demo video should show:
1. The website AI assistant performing a task request.
2. Claude discovering and using the MCP tools.
3. Codex discovering and using the MCP tools.
4. At least one unauthenticated or invalid-token request rejected with HTTP 401.

Do not show bearer tokens, API keys, passwords, the server `.env`, or private SSH key material. The video is intentionally left as a separate upload by the project owner.

## Submission notes

- Submit the repository URL together with the demo video.
- Keep `.env.example` in the repository, but never add the real `.env`.
- The Mermaid architecture source is in `docs/BONUS-MCP-ARCHITECTURE.md`.