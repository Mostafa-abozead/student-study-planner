
from app.models import Task, User, db


def test_student_cannot_view_another_students_task(client, app, create_task):
    task_id = create_task(title="Private task A")

    with app.app_context():
        other = User(email="other-student@example.com")
        other.set_password("another-strong-password")
        db.session.add(other)
        db.session.commit()

    other_client = app.test_client()

    login_response = other_client.post(
        "/login",
        data={
            "email": "other-student@example.com",
            "password": "another-strong-password",
        },
    )

    assert login_response.status_code == 302

    response = other_client.get(f"/tasks/{task_id}")

    assert response.status_code == 404


def test_students_only_see_their_own_tasks(client, app, create_task):
    create_task(title="Student A private task")

    with app.app_context():
        other = User(email="second-student@example.com")
        other.set_password("another-strong-password")
        db.session.add(other)
        db.session.commit()

    other_client = app.test_client()

    login_response = other_client.post(
        "/login",
        data={
            "email": "second-student@example.com",
            "password": "another-strong-password",
        },
    )

    assert login_response.status_code == 302

    response = other_client.get("/tasks")

    assert response.status_code == 200
    assert b"Student A private task" not in response.data
