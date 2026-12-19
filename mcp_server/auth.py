import hashlib
import json
from contextvars import ContextVar
from datetime import datetime, timezone

from sqlalchemy import select
from starlette.responses import JSONResponse

from app.models import MCPAccessToken, db

authenticated_user_id = ContextVar("authenticated_user_id", default=None)


class BearerTokenMiddleware:
    """Authenticate every MCP HTTP request using a hashed, revocable token."""

    def __init__(self, app, flask_app):
        self.app = app
        self.flask_app = flask_app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path = scope.get("path", "")
        if path == "/health":
            response = JSONResponse({"status": "ok", "service": "mcp"})
            await response(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))
        authorization = headers.get(b"authorization", b"").decode("latin-1")
        scheme, _, raw_token = authorization.partition(" ")
        if scheme.lower() != "bearer" or not raw_token or len(raw_token) > 512:
            await JSONResponse(
                {"error": "A valid Bearer token is required."}, status_code=401
            )(scope, receive, send)
            return

        token_digest = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
        user_id = None
        with self.flask_app.app_context():
            record = db.session.scalar(
                select(MCPAccessToken).where(
                    MCPAccessToken.token_hash == token_digest,
                    MCPAccessToken.revoked_at.is_(None),
                )
            )
            if record is not None:
                expires_at = record.expires_at
                if expires_at.tzinfo is None:
                    expires_at = expires_at.replace(tzinfo=timezone.utc)
                if expires_at > datetime.now(timezone.utc):
                    user_id = record.user_id
            db.session.remove()

        if user_id is None:
            await JSONResponse(
                {"error": "Invalid, expired, or revoked Bearer token."},
                status_code=401,
            )(scope, receive, send)
            return

        token = authenticated_user_id.set(user_id)
        try:
            await self.app(scope, receive, send)
        finally:
            authenticated_user_id.reset(token)
