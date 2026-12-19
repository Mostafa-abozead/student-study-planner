import pytest

from app.models import MCPAccessToken, Task, User, db
from mcp_server.auth import authenticated_user_id
from mcp_server.server import create_task as mcp_create_task
from mcp_server.server import list_tasks as mcp_list_tasks
from mcp_server.server import update_task as mcp_update_task


@pytest.fixture
def second_user(app):
    with app.app_context():
        user = User(email="second-student@example.com")
        user.set_password("another-test-password")
        db.session.add(user)
        db.session.commit()
        return user.id


def test_mcp_tools_require_authenticated_identity():
    with pytest.raises(PermissionError):
        mcp_list_tasks()


def test_mcp_list_tasks_is_scoped_to_authenticated_student(app, second_user):
    with app.app_context():
        first = User.query.filter_by(email="test-student@example.com").first()
        db.session.add_all(
            [
                Task(
                    user_id=first.id,
                    title="My task",
                    course="CSE363",
                    due_date="2026-12-20",
                    priority="High",
                    status="To Do",
                ),
                Task(
                    user_id=second_user,
                    title="Private task",
                    course="CSE",
                    due_date="2026-12-21",
                    priority="Low",
                    status="To Do",
                ),
            ]
        )
        db.session.commit()

    identity = authenticated_user_id.set(1)
    try:
        with app.app_context():
            tasks = mcp_list_tasks()
            assert [task["title"] for task in tasks] == ["My task"]
    finally:
        authenticated_user_id.reset(identity)


def test_mcp_create_and_update_task(app):
    identity = authenticated_user_id.set(1)
    try:
        created = mcp_create_task(
            title="Prepare exam",
            course="CSE363",
            due_date="2026-12-25",
            priority="Medium",
        )
        assert created["title"] == "Prepare exam"

        updated = mcp_update_task(created["id"], status="In Progress")
        assert updated["status"] == "In Progress"
    finally:
        authenticated_user_id.reset(identity)


def test_mcp_create_rejects_invalid_task_data():
    identity = authenticated_user_id.set(1)
    try:
        with pytest.raises(ValueError, match="title"):
            mcp_create_task(
                title="",
                course="CSE363",
                due_date="not-a-date",
            )
    finally:
        authenticated_user_id.reset(identity)


def test_mcp_update_cannot_change_another_students_task(app, second_user):
    with app.app_context():
        task = Task(
            user_id=second_user,
            title="Private task",
            course="CSE",
            due_date="2026-12-21",
            priority="Low",
            status="To Do",
        )
        db.session.add(task)
        db.session.commit()
        task_id = task.id

    identity = authenticated_user_id.set(1)
    try:
        with pytest.raises(ValueError, match="Task not found"):
            mcp_update_task(task_id, title="Changed")
    finally:
        authenticated_user_id.reset(identity)


def test_token_digest_is_not_plaintext(app):
    import hashlib

    with app.app_context():
        user = User.query.filter_by(email="test-student@example.com").first()
        digest = hashlib.sha256(b"sample-token").hexdigest()
        record = MCPAccessToken(user_id=user.id, token_hash=digest, name="test")
        db.session.add(record)
        db.session.commit()
        assert record.token_hash != "sample-token"
