import logging
import os

import uvicorn
from mcp.server.fastmcp import FastMCP

from app import create_app
from app.task_service import (
    create_task_for_user,
    list_tasks_for_user,
    update_task_for_user,
)
from .auth import BearerTokenMiddleware, authenticated_user_id

logger = logging.getLogger(__name__)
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
    return {
        "id": task.id,
        "title": task.title,
        "course": task.course,
        "description": task.description or "",
        "due_date": task.due_date.isoformat(),
        "priority": task.priority,
        "status": task.status,
    }


@mcp.tool()
def list_tasks(limit: int = 20) -> list[dict]:
    """List the authenticated student's tasks, ordered by due date."""
    user_id = _user_id()
    try:
        with _get_flask_app().app_context():
            tasks = list_tasks_for_user(user_id, limit=limit)
            result = [_task_dict(task) for task in tasks]
        logger.info("MCP tool=list_tasks caller_id=%s status=success", user_id)
        return result
    except Exception as error:
        logger.warning(
            "MCP tool=list_tasks caller_id=%s status=failure error_type=%s",
            user_id,
            type(error).__name__,
        )
        raise


@mcp.tool()
def create_task(
    title: str,
    course: str,
    due_date: str,
    description: str = "",
    priority: str = "Medium",
    status: str = "To Do",
) -> dict:
    """Create a validated task for the authenticated student."""
    user_id = _user_id()
    payload = {
        "title": title,
        "course": course,
        "due_date": due_date,
        "description": description,
        "priority": priority,
        "status": status,
    }
    try:
        with _get_flask_app().app_context():
            task = create_task_for_user(user_id, payload)
            result = _task_dict(task)
        logger.info("MCP tool=create_task caller_id=%s status=success", user_id)
        return result
    except Exception as error:
        logger.warning(
            "MCP tool=create_task caller_id=%s status=failure error_type=%s",
            user_id,
            type(error).__name__,
        )
        raise


@mcp.tool()
def update_task(
    task_id: int,
    title: str | None = None,
    course: str | None = None,
    due_date: str | None = None,
    description: str | None = None,
    priority: str | None = None,
    status: str | None = None,
) -> dict:
    """Update a task owned by the authenticated student."""
    user_id = _user_id()
    changes = {
        "title": title,
        "course": course,
        "due_date": due_date,
        "description": description,
        "priority": priority,
        "status": status,
    }
    try:
        with _get_flask_app().app_context():
            task = update_task_for_user(user_id, task_id, changes)
            result = _task_dict(task)
        logger.info("MCP tool=update_task caller_id=%s status=success", user_id)
        return result
    except Exception as error:
        logger.warning(
            "MCP tool=update_task caller_id=%s status=failure error_type=%s",
            user_id,
            type(error).__name__,
        )
        raise


def create_asgi_app():
    app = configure_flask_app(create_app())
    mcp_app = mcp.streamable_http_app()
    mcp_app.add_middleware(BearerTokenMiddleware, flask_app=app)
    return mcp_app


if __name__ == "__main__":
    uvicorn.run(
        create_asgi_app(),
        host=os.environ.get("MCP_HOST", "127.0.0.1"),
        port=int(os.environ.get("MCP_PORT", "8001")),
        log_level="info",
    )
