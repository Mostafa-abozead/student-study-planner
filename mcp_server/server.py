import os

import uvicorn
from sqlalchemy import select
from mcp.server.fastmcp import FastMCP

from app import create_app
from app.models import Task, db
from app.validation import validate_task_form
from .auth import BearerTokenMiddleware, authenticated_user_id

flask_app = None
mcp = FastMCP("Student Study Planner", host="0.0.0.0", stateless_http=True)

def configure_flask_app(app):
    global flask_app
    flask_app = app
    return app

def _get_flask_app():
    if flask_app is None:
        raise RuntimeError("MCP Flask application has not been initialized.")
    return flask_app

def _user_id():
    user_id = authenticated_user_id.get()
    if user_id is None:
        raise PermissionError("Authentication is required.")
    return user_id

def _task_dict(task):
    return {"id": task.id, "title": task.title, "course": task.course,
            "description": task.description or "", "due_date": task.due_date.isoformat(),
            "priority": task.priority, "status": task.status}

@mcp.tool()
def list_tasks(limit: int = 20) -> list[dict]:
    """List the authenticated student tasks, ordered by due date."""
    user_id = _user_id()
    if not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100.")
    with _get_flask_app().app_context():
        tasks = db.session.scalars(select(Task).where(Task.user_id == user_id)
            .order_by(Task.due_date.asc(), Task.id.asc()).limit(limit)).all()
        return [_task_dict(task) for task in tasks]

@mcp.tool()
def create_task(title: str, course: str, due_date: str, description: str = "",
                priority: str = "Medium", status: str = "To Do") -> dict:
    """Create a task for the authenticated student after server-side validation."""
    user_id = _user_id()
    values, errors = validate_task_form({"title": title, "course": course,
        "due_date": due_date, "description": description, "priority": priority, "status": status})
    if errors:
        raise ValueError(json_errors(errors))
    with _get_flask_app().app_context():
        task = Task(user_id=user_id, **values)
        db.session.add(task)
        db.session.commit()
        return _task_dict(task)

@mcp.tool()
def update_task(task_id: int, title: str | None = None, course: str | None = None,
                due_date: str | None = None, description: str | None = None,
                priority: str | None = None, status: str | None = None) -> dict:
    """Update only a task owned by the authenticated student."""
    user_id = _user_id()
    with _get_flask_app().app_context():
        task = db.session.scalar(select(Task).where(Task.id == task_id, Task.user_id == user_id))
        if task is None:
            raise ValueError("Task not found.")
        payload = {"title": task.title if title is None else title,
            "course": task.course if course is None else course,
            "due_date": task.due_date.isoformat() if due_date is None else due_date,
            "description": (task.description or "") if description is None else description,
            "priority": task.priority if priority is None else priority,
            "status": task.status if status is None else status}
        values, errors = validate_task_form(payload)
        if errors:
            raise ValueError(json_errors(errors))
        for field, value in values.items():
            setattr(task, field, value)
        db.session.commit()
        return _task_dict(task)

def json_errors(errors):
    return "; ".join(f"{field}: {message}" for field, message in errors.items())

def create_asgi_app():
    app = configure_flask_app(create_app())
    mcp_app = mcp.streamable_http_app()
    mcp_app.add_middleware(BearerTokenMiddleware, flask_app=app)
    return mcp_app

if __name__ == "__main__":
    uvicorn.run(create_asgi_app(), host=os.environ.get("MCP_HOST", "127.0.0.1"),
                port=int(os.environ.get("MCP_PORT", "8001")), log_level="info")
