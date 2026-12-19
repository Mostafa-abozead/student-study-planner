from datetime import date

import pytest

from app.models import Task, User, db
from app.task_service import (
    TaskNotFoundError,
    TaskValidationError,
    create_task_for_user,
    list_tasks_for_user,
    update_task_for_user,
)


def _user_id(email):
    user = User(email=email)
    user.set_password("test-password-123")
    db.session.add(user)
    db.session.commit()
    return user.id


def test_list_tasks_returns_only_user_tasks_in_due_date_order(app):
    with app.app_context():
        first_id = _user_id("service-one@example.com")
        second_id = _user_id("service-two@example.com")
        db.session.add_all(
            [
                Task(user_id=first_id, title="Later", course="CSE363", due_date=date(2027, 1, 20), priority="Low", status="To Do"),
                Task(user_id=first_id, title="Sooner", course="CSE363", due_date=date(2027, 1, 10), priority="High", status="To Do"),
                Task(user_id=second_id, title="Private", course="CSE363", due_date=date(2027, 1, 5), priority="Medium", status="To Do"),
            ]
        )
        db.session.commit()

        tasks = list_tasks_for_user(first_id)

        assert [task.title for task in tasks] == ["Sooner", "Later"]


@pytest.mark.parametrize("limit", [0, -1, 101, True, "10"])
def test_list_tasks_rejects_invalid_limit(app, limit):
    with app.app_context():
        user_id = _user_id("limit-test@example.com")
        with pytest.raises(ValueError, match="limit must be between 1 and 100"):
            list_tasks_for_user(user_id, limit=limit)


def test_create_and_update_task_use_shared_validation(app):
    with app.app_context():
        user_id = _user_id("crud-service@example.com")
        task = create_task_for_user(
            user_id,
            {
                "title": "Prepare exam",
                "course": "CSE363",
                "due_date": "2027-01-25",
                "description": "Review notes",
                "priority": "Medium",
                "status": "To Do",
            },
        )

        updated = update_task_for_user(user_id, task.id, {"status": "In Progress"})

        assert updated.title == "Prepare exam"
        assert updated.status == "In Progress"


def test_create_task_rejects_invalid_data(app):
    with app.app_context():
        user_id = _user_id("invalid-service@example.com")
        with pytest.raises(TaskValidationError):
            create_task_for_user(
                user_id,
                {"title": "", "course": "CSE363", "due_date": "not-a-date"},
            )


def test_update_task_does_not_disclose_other_users_task(app):
    with app.app_context():
        owner_id = _user_id("owner-service@example.com")
        other_id = _user_id("other-service@example.com")
        task = create_task_for_user(
            owner_id,
            {
                "title": "Private task",
                "course": "CSE363",
                "due_date": "2027-01-25",
                "priority": "Medium",
                "status": "To Do",
            },
        )

        with pytest.raises(TaskNotFoundError, match="Task not found"):
            update_task_for_user(other_id, task.id, {"title": "Unauthorized change"})
