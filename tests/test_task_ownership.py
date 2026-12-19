from app.models import Task, User, db


def test_student_cannot_view_another_students_task(client, app, create_task):
    task_id = create_task(title="Private task A")
    with app.app_context():
        other = User(email="other-student@example.com")
        other.set_password("another-strong-password")
        db.session.add(other)
        db.session.commit()
        other_id = other.id

    other_client = app.test_client()
    with other_client.session_transaction() as session:
        session["_user_id"] = str(other_id)
        session["_fresh"] = True

    response = other_client.get(f"/tasks/{task_id}")
    assert response.status_code == 404


def test_student_task_list_does_not_include_other_students_tasks(client, app, create_task):
    create_task(title="Visible task")
    with app.app_context():
        other = User(email="list-other@example.com")
        other.set_password("another-strong-password")
        db.session.add(other)
        db.session.flush()
        db.session.add(Task(
            user_id=other.id,
            title="Hidden task",
            course="BIO101",
            due_date=__import__("datetime").date(2026, 12, 20),
            priority="Medium",
            status="To Do",
        ))
        db.session.commit()

    response = client.get("/tasks")
    assert response.status_code == 200
    assert b"Visible task" in response.data
    assert b"Hidden task" not in response.data
