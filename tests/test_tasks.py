from datetime import date

import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError

from app.models import Task, db
from tests.conftest import task_payload


def task_count(app):
    with app.app_context():
        return db.session.scalar(select(func.count()).select_from(Task))


def test_create_and_retrieve_task(client, app):
    response = client.post("/tasks", data=task_payload(), follow_redirects=True)

    assert response.status_code == 200
    assert b"Milestone B report" in response.data
    assert b"CSE363" in response.data
    assert b"To Do" in response.data

    with app.app_context():
        task = db.session.scalar(select(Task))
        assert task.title == "Milestone B report"
        assert task.course == "CSE363"
        assert task.description == "Draft the local Docker checkpoint report."
        assert task.due_date == date(2026, 12, 20)
        assert task.priority == "High"
        assert task.status == "To Do"

    list_response = client.get("/tasks")
    assert list_response.status_code == 200
    assert b"Milestone B report" in list_response.data


def test_index_redirects_to_task_list(client):
    response = client.get("/")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/tasks")


def test_list_page_when_no_tasks(client):
    response = client.get("/tasks")

    assert response.status_code == 200
    assert b"No tasks yet" in response.data
    assert b"Create a task" in response.data


def test_dashboard_summary_counts_all_tasks_when_filtered(client, create_task):
    create_task(title="Todo 1", course="CSE363", status="To Do")
    create_task(title="Todo 2", course="MTH101", status="To Do")
    create_task(title="In progress", course="CSE363", status="In Progress")
    create_task(title="Completed 1", course="CSE363", status="Completed")
    create_task(title="Completed 2", course="BIO101", status="Completed")

    response = client.get("/tasks?course=CSE363")

    assert response.status_code == 200
    assert (
        b'<span class="stat-label">Total tasks</span>\n'
        b'      <strong class="stat-value">5</strong>'
    ) in response.data
    assert (
        b'<span class="stat-label">To do</span>\n'
        b'      <strong class="stat-value">2</strong>'
    ) in response.data
    assert (
        b'<span class="stat-label">In progress</span>\n'
        b'      <strong class="stat-value">1</strong>'
    ) in response.data
    assert (
        b'<span class="stat-label">Completed</span>\n'
        b'      <strong class="stat-value">2</strong>'
    ) in response.data
    assert b'aria-label="View 2 to-do tasks"' in response.data
    assert b'aria-label="View 1 task in progress"' in response.data
    assert b'aria-label="View 2 completed tasks"' in response.data
    assert b'<a class="stat-card stat-total" href="/tasks"' in response.data
    assert b'href="/tasks?status=To+Do"' in response.data
    assert b'href="/tasks?status=In+Progress"' in response.data
    assert b'href="/tasks?status=Completed"' in response.data
    assert b"Todo 2" not in response.data
    assert b"3 tasks shown" in response.data


@pytest.mark.parametrize(
    ("field", "message"),
    [
        ("title", b"Title is required."),
        ("course", b"Course is required."),
        ("due_date", b"Due date is required."),
    ],
)
def test_create_rejects_missing_required_fields(client, app, field, message):
    payload = task_payload()
    del payload[field]

    response = client.post("/tasks", data=payload)

    assert response.status_code == 400
    assert message in response.data
    assert task_count(app) == 0


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("due_date", "2026-02-30", b"Enter a valid due date"),
        ("due_date", "20-12-2026", b"Enter a valid due date"),
        ("priority", "Urgent", b"Choose a valid priority."),
        ("status", "Done", b"Choose a valid status."),
    ],
)
def test_create_rejects_invalid_values(client, app, field, value, message):
    response = client.post("/tasks", data=task_payload(**{field: value}))

    assert response.status_code == 400
    assert message in response.data
    assert task_count(app) == 0


def test_create_trims_whitespace_and_rejects_blank_title(client, app):
    response = client.post("/tasks", data=task_payload(title="   ", course="  CSE363  "))

    assert response.status_code == 400
    assert b"Title is required." in response.data
    assert b'value="CSE363"' in response.data
    assert task_count(app) == 0


def test_create_rejects_overlong_title(client, app):
    response = client.post("/tasks", data=task_payload(title="x" * 201))

    assert response.status_code == 400
    assert b"Title must be 200 characters or fewer." in response.data
    assert task_count(app) == 0


def test_create_defaults_preserved_on_validation_error(client):
    response = client.post(
        "/tasks",
        data=task_payload(title="", description="Keep this description"),
    )

    assert b"Keep this description" in response.data


def test_update_task_and_status(client, app, create_task):
    task_id = create_task()

    response = client.post(
        f"/tasks/{task_id}/edit",
        data=task_payload(
            title="Updated milestone report",
            course="CSE364",
            due_date="2027-01-05",
            priority="Low",
            status="Completed",
            description="Updated description.",
        ),
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Updated milestone report" in response.data
    assert b"Completed" in response.data

    with app.app_context():
        task = db.session.get(Task, task_id)
        assert task.title == "Updated milestone report"
        assert task.course == "CSE364"
        assert task.due_date == date(2027, 1, 5)
        assert task.priority == "Low"
        assert task.status == "Completed"
        assert task.description == "Updated description."


def test_update_rejects_invalid_input_without_changing_record(
    client, app, create_task
):
    task_id = create_task()

    response = client.post(
        f"/tasks/{task_id}/edit",
        data=task_payload(title="", status="Done"),
    )

    assert response.status_code == 400
    assert b"Title is required." in response.data
    assert b"Choose a valid status." in response.data

    with app.app_context():
        task = db.session.get(Task, task_id)
        assert task.title == "Milestone B report"
        assert task.status == "To Do"


def test_update_status_quick_action(client, app, create_task):
    task_id = create_task()

    response = client.post(
        f"/tasks/{task_id}/status",
        data={"status": "In Progress"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"In Progress" in response.data

    with app.app_context():
        assert db.session.get(Task, task_id).status == "In Progress"


def test_update_status_rejects_unknown_value(client, app, create_task):
    task_id = create_task()

    response = client.post(f"/tasks/{task_id}/status", data={"status": "Done"})

    assert response.status_code == 400
    assert b"Choose a valid status." in response.data

    with app.app_context():
        assert db.session.get(Task, task_id).status == "To Do"


def test_filter_by_course_status_and_priority(client, create_task):
    create_task(title="Database assignment", course="CSE363", status="To Do", priority="High")
    create_task(title="Database lab", course="CSE363", status="In Progress", priority="Low")
    create_task(title="Calculus revision", course="MTH101", status="Completed", priority="High")

    course_response = client.get("/tasks?course=CSE363")
    assert b"Database assignment" in course_response.data
    assert b"Database lab" in course_response.data
    assert b"Calculus revision" not in course_response.data

    status_response = client.get("/tasks?status=Completed")
    assert b"Calculus revision" in status_response.data
    assert b"Database assignment" not in status_response.data
    assert b"Database lab" not in status_response.data

    priority_response = client.get("/tasks?priority=High")
    assert b"Database assignment" in priority_response.data
    assert b"Calculus revision" in priority_response.data
    assert b"Database lab" not in priority_response.data

    combined_response = client.get("/tasks?course=CSE363&status=To%20Do&priority=High")
    assert b"Database assignment" in combined_response.data
    assert b"Database lab" not in combined_response.data
    assert b"Calculus revision" not in combined_response.data


def test_invalid_filter_values_are_ignored(client, create_task):
    create_task(title="Database assignment")

    response = client.get("/tasks?status=Done&priority=Urgent")

    assert response.status_code == 200
    assert b"Database assignment" in response.data


def test_filter_with_no_matches_shows_empty_state(client, create_task):
    create_task(title="Database assignment", course="CSE363")

    response = client.get("/tasks?course=MTH101")

    assert response.status_code == 200
    assert b"No matching tasks" in response.data
    assert b'href="/tasks">Clear filters</a>' in response.data
    assert b"Database assignment" not in response.data


def test_missing_task_returns_404(client):
    response = client.get("/tasks/9999")

    assert response.status_code == 404
    assert b"Page not found" in response.data


def test_delete_task_requires_confirmation_and_uses_post(client, app, create_task):
    task_id = create_task()

    confirmation = client.get(f"/tasks/{task_id}/delete")

    assert confirmation.status_code == 200
    assert b"Delete this task?" in confirmation.data
    assert b'method="post"' in confirmation.data
    with app.app_context():
        assert db.session.get(Task, task_id) is not None

    response = client.post(f"/tasks/{task_id}/delete")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/tasks")
    with app.app_context():
        assert db.session.get(Task, task_id) is None
    assert client.get(f"/tasks/{task_id}").status_code == 404


def test_task_list_handles_database_failure(client, monkeypatch):
    rollback_calls = []

    def fail_execute(*args, **kwargs):
        raise SQLAlchemyError("simulated read failure")

    monkeypatch.setattr(db.session, "execute", fail_execute)
    monkeypatch.setattr(db.session, "rollback", lambda: rollback_calls.append(True))

    response = client.get("/tasks")

    assert response.status_code == 503
    assert b"Could not complete the request" in response.data
    assert rollback_calls == [True]


def test_task_detail_handles_database_failure(
    client, create_task, monkeypatch
):
    task_id = create_task()
    rollback_calls = []

    def fail_get(*args, **kwargs):
        raise SQLAlchemyError("simulated read failure")

    monkeypatch.setattr(db.session, "get", fail_get)
    monkeypatch.setattr(db.session, "rollback", lambda: rollback_calls.append(True))

    response = client.get(f"/tasks/{task_id}")

    assert response.status_code == 503
    assert b"Could not complete the request" in response.data
    assert rollback_calls == [True]


def test_create_handles_database_failure(client, app, monkeypatch):
    def fail_commit():
        raise SQLAlchemyError("simulated database outage")

    monkeypatch.setattr(db.session, "commit", fail_commit)

    response = client.post("/tasks", data=task_payload())

    assert response.status_code == 500
    assert b"The task could not be saved" in response.data
    assert task_count(app) == 0


def test_update_handles_database_failure(client, app, create_task, monkeypatch):
    task_id = create_task()

    def fail_commit():
        raise SQLAlchemyError("simulated database outage")

    monkeypatch.setattr(db.session, "commit", fail_commit)

    response = client.post(
        f"/tasks/{task_id}/edit",
        data=task_payload(title="This should not be saved"),
    )

    assert response.status_code == 503
    assert b"database is unavailable" in response.data

    with app.app_context():
        assert db.session.get(Task, task_id).title == "Milestone B report"
