from app.models import User, db


def register(client, email, password="strong-password-123"):
    return client.post("/signup", data={
        "email": email,
        "password": password,
        "confirm_password": password,
    }, follow_redirects=False)


def test_signup_creates_hashed_account_and_logs_in(app):
    client = app.test_client()
    response = register(client, "new-student@example.com")
    assert response.status_code == 302
    with app.app_context():
        user = db.session.query(User).filter_by(email="new-student@example.com").one()
        assert user.password_hash != "strong-password-123"
        assert user.check_password("strong-password-123")


def test_signup_rejects_short_password(app):
    client = app.test_client()
    response = client.post("/signup", data={
        "email": "short@example.com",
        "password": "short",
        "confirm_password": "short",
    })
    assert response.status_code == 200
    assert b"between 12 and 128" in response.data


def test_signup_rejects_duplicate_email(app):
    client = app.test_client()
    with app.app_context():
        user = User(email="test-student@example.com")
        user.set_password("test-password-123")
        db.session.add(user)
        db.session.commit()
    response = register(client, "test-student@example.com")
    assert response.status_code == 200
    assert b"already exists" in response.data


def test_private_task_pages_redirect_without_login(app):
    anonymous = app.test_client()
    response = anonymous.get("/tasks")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]
