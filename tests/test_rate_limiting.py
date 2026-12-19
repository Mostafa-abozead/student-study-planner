from datetime import datetime, timedelta, timezone
import hashlib

from app.models import RateLimitBucket, db
from app.rate_limit import consume_rate_limit


def test_fixed_window_allows_limit_then_blocks_and_resets(app):
    with app.app_context():
        assert consume_rate_limit("test", "student-1", 2, 60) is True
        assert consume_rate_limit("test", "student-1", 2, 60) is True
        assert consume_rate_limit("test", "student-1", 2, 60) is False

        key = hashlib.sha256(b"test:student-1").hexdigest()
        bucket = db.session.get(RateLimitBucket, key)
        bucket.window_started_at = datetime.now(timezone.utc) - timedelta(seconds=61)
        db.session.commit()

        assert consume_rate_limit("test", "student-1", 2, 60) is True


def test_login_rate_limit_returns_429_after_ten_attempts(app):
    anonymous = app.test_client()

    for _ in range(10):
        response = anonymous.post(
            "/login", data={"email": "missing@example.com", "password": "wrong"}
        )
        assert response.status_code == 200

    response = anonymous.post(
        "/login", data={"email": "missing@example.com", "password": "wrong"}
    )
    assert response.status_code == 429


def test_signup_rate_limit_returns_429_after_five_attempts(app):
    anonymous = app.test_client()

    for _ in range(5):
        response = anonymous.post(
            "/signup",
            data={
                "email": "not-an-email",
                "password": "long-enough-password",
                "confirm_password": "long-enough-password",
            },
        )
        assert response.status_code == 200

    response = anonymous.post(
        "/signup",
        data={
            "email": "not-an-email",
            "password": "long-enough-password",
            "confirm_password": "long-enough-password",
        },
    )
    assert response.status_code == 429


def test_assistant_daily_limit_returns_429(client, app, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    with app.app_context():
        for _ in range(100):
            assert consume_rate_limit("assistant-daily", 1, 100, 86400) is True

    response = client.post("/api/assistant/chat", json={"prompt": "Show my tasks"})
    assert response.status_code == 429
    assert b"Daily AI request limit" in response.data


def test_assistant_minute_limit_returns_429(client, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    for _ in range(10):
        response = client.post(
            "/api/assistant/chat", json={"prompt": "Show my tasks"}
        )
        assert response.status_code == 503

    response = client.post("/api/assistant/chat", json={"prompt": "Show my tasks"})
    assert response.status_code == 429
    assert b"wait a minute" in response.data
