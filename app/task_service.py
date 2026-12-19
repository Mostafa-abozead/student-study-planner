from sqlalchemy import select

from .models import Task, db
from .validation import validate_task_form


class TaskValidationError(ValueError):
    """Raised when task input does not satisfy application validation rules."""

    def __init__(self, errors):
        self.errors = errors
        super().__init__("; ".join(f"{field}: {message}" for field, message in errors.items()))


class TaskNotFoundError(ValueError):
    """Raised when a task is missing or is not owned by the requested user."""


def list_tasks_for_user(user_id, limit=20):
    """Return tasks belonging to one user, ordered by due date and ID."""
    if not isinstance(limit, int) or not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100.")

    statement = (
        select(Task)
        .where(Task.user_id == user_id)
        .order_by(Task.due_date.asc(), Task.id.asc())
        .limit(limit)
    )
    return db.session.scalars(statement).all()


def create_task_for_user(user_id, payload):
    """Validate and create a task for the specified authenticated user."""
    values, errors = validate_task_form(payload)
    if errors:
        raise TaskValidationError(errors)

    task = Task(user_id=user_id, **values)
    db.session.add(task)
    db.session.commit()
    return task


def update_task_for_user(user_id, task_id, changes):
    """Validate and update only a task owned by the specified user."""
    task = db.session.scalar(
        select(Task).where(Task.id == task_id, Task.user_id == user_id)
    )
    if task is None:
        raise TaskNotFoundError("Task not found.")

    payload = {
        "title": task.title,
        "course": task.course,
        "due_date": task.due_date.isoformat(),
        "description": task.description or "",
        "priority": task.priority,
        "status": task.status,
    }
    for field in payload:
        if field in changes and changes[field] is not None:
            payload[field] = changes[field]

    values, errors = validate_task_form(payload)
    if errors:
        raise TaskValidationError(errors)

    for field, value in values.items():
        setattr(task, field, value)
    db.session.commit()
    return task
