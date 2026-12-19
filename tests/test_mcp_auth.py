import asyncio
import hashlib
from datetime import datetime, timedelta, timezone

from app.models import MCPAccessToken, User, db
from mcp_server.auth import BearerTokenMiddleware, authenticated_user_id

async def invoke(middleware, headers):
    messages = []
    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}
    async def send(message):
        messages.append(message)
    scope = {"type": "http", "path": "/mcp", "headers": headers}
    await middleware(scope, receive, send)
    return messages

def response_status(messages):
    return next(item["status"] for item in messages if item["type"] == "http.response.start")

def test_missing_token_rejected(app):
    async def endpoint(scope, receive, send):
        await send({"type": "http.response.start", "status": 204, "headers": []})
        await send({"type": "http.response.body", "body": b""})
    messages = asyncio.run(invoke(BearerTokenMiddleware(endpoint, app), []))
    assert response_status(messages) == 401

def test_invalid_token_rejected(app):
    async def endpoint(scope, receive, send):
        await send({"type": "http.response.start", "status": 204, "headers": []})
        await send({"type": "http.response.body", "body": b""})
    headers = [(b"authorization", b"Bearer not-valid") ]
    messages = asyncio.run(invoke(BearerTokenMiddleware(endpoint, app), headers))
    assert response_status(messages) == 401

def test_valid_token_sets_request_identity(app):
    with app.app_context():
        user = User(email="mcp-auth@example.com")
        user.set_password("mcp-auth-test-password")
        db.session.add(user)
        db.session.commit()
        user_id = user.id
        raw = "mcp-valid-token-for-test"
        db.session.add(MCPAccessToken(user_id=user_id,
            token_hash=hashlib.sha256(raw.encode()).hexdigest(),
            name="test",
            expires_at=datetime.now(timezone.utc) + timedelta(days=1)))
        db.session.commit()
    seen = []
    async def endpoint(scope, receive, send):
        seen.append(authenticated_user_id.get())
        await send({"type": "http.response.start", "status": 204, "headers": []})
        await send({"type": "http.response.body", "body": b""})
    headers = [(b"authorization", b"Bearer mcp-valid-token-for-test")]
    messages = asyncio.run(invoke(BearerTokenMiddleware(endpoint, app), headers))
    assert response_status(messages) == 204
    assert seen == [user_id]

def test_expired_token_rejected(app):
    with app.app_context():
        user = User(email="mcp-expired@example.com")
        user.set_password("mcp-expired-test-password")
        db.session.add(user)
        db.session.commit()
        raw = "mcp-expired-token"
        db.session.add(MCPAccessToken(user_id=user.id,
            token_hash=hashlib.sha256(raw.encode()).hexdigest(),
            name="expired",
            expires_at=datetime.now(timezone.utc) - timedelta(days=1)))
        db.session.commit()
    async def endpoint(scope, receive, send):
        await send({"type": "http.response.start", "status": 204, "headers": []})
        await send({"type": "http.response.body", "body": b""})
    headers = [(b"authorization", b"Bearer mcp-expired-token")]
    messages = asyncio.run(invoke(BearerTokenMiddleware(endpoint, app), headers))
    assert response_status(messages) == 401
