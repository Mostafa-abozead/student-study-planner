import pytest
from sqlalchemy.pool import StaticPool

from app import create_app
from app.models import Task, User, db



@pytest.fixture
def app():
    """Application configured with an in-memory SQLite database.

    SQLite is used only for fast, isolated tests. The application itself is
    configured for PostgreSQL through DATABASE_URL.
    """
    test_app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test-only-secret",
            "WTF_CSRF_ENABLED": False,
            "SQLALCHEMY_DATABASE_URI": "sqlite://",
            "SQLALCHEMY_ENGINE_OPTIONS": {
                "connect_args": {"check_same_thread": False},
                "poolclass": StaticPool,
            },
        }
    )

    with test_app.app_context():
        db.create_all()
        yield test_app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    test_client = app.test_client()
    with app.app_context():
        user = User(email="test-student@example.com")
        user.set_password("test-password-123")
        db.session.add(user)
        db.session.commit()
        user_id = user.id
    with test_client.session_transaction() as session:
        session["_user_id"] = str(user_id)
        session["_fresh"] = True
    return test_client


def task_payload(**overrides):
    payload = {
        "title": "Milestone B report",
        "course": "CSE363",
        "description": "Draft the local Docker checkpoint report.",
        "due_date": "2026-12-20",
        "priority": "High",
        "status": "To Do",
    }
    payload.update(overrides)
    return payload


@pytest.fixture
def create_task(client, app):
    def _create(**overrides):
        response = client.post("/tasks", data=task_payload(**overrides))
        assert response.status_code == 302
        with app.app_context():
            task = db.session.query(Task).order_by(Task.id.desc()).first()
            assert task is not None
            return task.id

    return _create
