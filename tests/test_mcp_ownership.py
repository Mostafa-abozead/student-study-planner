from datetime import date

import pytest

from app.models import Task, User, db
from mcp_server import server
from mcp_server.auth import authenticated_user_id


def _create_second_student(app):
    with app.app_context():
        student = User(email="mcp-other-student@example.com")
        student.set_password("another-strong-password")
        db.session.add(student)
        db.session.commit()
        return student.id


def _run_as_student(app, user_id, operation, *args, **kwargs):
    server.configure_flask_app(app)
    identity_token = authenticated_user_id.set(user_id)
    try:
        return operation(*args, **kwargs)
    finally:
        authenticated_user_id.reset(identity_token)


def test_mcp_list_tasks_returns_only_authenticated_students_tasks(
    app, create_task
):
    own_task_id = create_task(title="Student A private task")
    other_user_id = _create_second_student(app)

    with app.app_context():
        other_task = Task(
            user_id=other_user_id,
            title="Student B private task",
            course="Cloud Computing",
            description="Must not be visible to Student A.",
            due_date=date(2027, 3, 1),
            priority="Medium",
            status="To Do",
        )
        db.session.add(other_task)
        db.session.commit()

    with app.app_context():
        own_user_id = db.session.query(User).filter_by(
            email="test-student@example.com"
        ).one().id

    tasks = _run_as_student(app, own_user_id, server.list_tasks)

    assert [task["id"] for task in tasks] == [own_task_id]
    assert all(task["title"] != "Student B private task" for task in tasks)


def test_mcp_update_task_rejects_another_students_task(app, client):
    other_user_id = _create_second_student(app)

    with app.app_context():
        other_task = Task(
            user_id=other_user_id,
            title="Student B protected task",
            course="Cloud Computing",
            description="Do not modify this task.",
            due_date=date(2027, 3, 1),
            priority="High",
            status="To Do",
        )
        db.session.add(other_task)
        db.session.commit()
        other_task_id = other_task.id

    with app.app_context():
        own_user_id = db.session.query(User).filter_by(
            email="test-student@example.com"
        ).one().id

    with pytest.raises(ValueError, match="Task not found"):
        _run_as_student(
            app,
            own_user_id,
            server.update_task,
            other_task_id,
            status="Completed",
        )

    with app.app_context():
        unchanged = db.session.get(Task, other_task_id)
        assert unchanged.status == "To Do"
        assert unchanged.title == "Student B protected task"


def test_mcp_create_task_assigns_task_to_authenticated_student(app, client):
    with app.app_context():
        own_user_id = db.session.query(User).filter_by(
            email="test-student@example.com"
        ).one().id

    created = _run_as_student(
        app,
        own_user_id,
        server.create_task,
        title="MCP ownership test",
        course="Cloud Computing",
        due_date="2027-04-10",
        description="Created through the MCP tool.",
        priority="High",
        status="To Do",
    )

    with app.app_context():
        stored = db.session.get(Task, created["id"])
        assert stored is not None
        assert stored.user_id == own_user_id
