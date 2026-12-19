import asyncio
import hashlib
from datetime import datetime, timedelta, timezone

from app.models import MCPAccessToken, db
from mcp_server import agent
from mcp_server.auth import BearerTokenMiddleware


def _stored_token_for(raw_token):
    digest = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
    return db.session.query(MCPAccessToken).filter_by(token_hash=digest).one()


def test_assistant_revokes_temporary_token_after_success(
    app, client, monkeypatch
):
    monkeypatch.setenv("GEMINI_API_KEY", "test-only-key")
    captured = {}

    async def fake_run_agent(**kwargs):
        captured["token"] = kwargs["token"]
        return "Test assistant reply"

    monkeypatch.setattr(agent, "run_agent", fake_run_agent)

    response = client.post(
        "/api/assistant/chat", json={"prompt": "Show my tasks"}
    )

    assert response.status_code == 200
    assert response.json["reply"] == "Test assistant reply"

    with app.app_context():
        record = _stored_token_for(captured["token"])
        assert record.revoked_at is not None
        assert record.token_hash != captured["token"]


def test_assistant_revokes_temporary_token_after_agent_error(
    app, client, monkeypatch
):
    monkeypatch.setenv("GEMINI_API_KEY", "test-only-key")
    captured = {}

    async def failing_run_agent(**kwargs):
        captured["token"] = kwargs["token"]
        raise RuntimeError("Simulated provider failure")

    monkeypatch.setattr(agent, "run_agent", failing_run_agent)

    response = client.post(
        "/api/assistant/chat", json={"prompt": "Show my tasks"}
    )

    assert response.status_code == 502

    with app.app_context():
        record = _stored_token_for(captured["token"])
        assert record.revoked_at is not None


def test_revoked_token_is_rejected_by_mcp_middleware(app):
    from app.models import MCPAccessToken, User

    with app.app_context():
        user = User(email="revoked-token@example.com")
        user.set_password("test-password-123")
        db.session.add(user)
        db.session.commit()

        raw_token = "revoked-token-for-middleware-test"
        db.session.add(
            MCPAccessToken(
                user_id=user.id,
                token_hash=hashlib.sha256(raw_token.encode()).hexdigest(),
                name="revoked test",
                expires_at=datetime.now(timezone.utc) + timedelta(minutes=5),
                revoked_at=datetime.now(timezone.utc),
            )
        )
        db.session.commit()

    messages = []

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message):
        messages.append(message)

    async def endpoint(scope, receive, send):
        await send(
            {"type": "http.response.start", "status": 204, "headers": []}
        )
        await send({"type": "http.response.body", "body": b""})

    scope = {
        "type": "http",
        "path": "/mcp",
        "headers": [
            (b"authorization", f"Bearer {raw_token}".encode("ascii"))
        ],
    }
    asyncio.run(BearerTokenMiddleware(endpoint, app)(scope, receive, send))

    status = next(
        item["status"]
        for item in messages
        if item["type"] == "http.response.start"
    )
    assert status == 401
