from flask import (
    Blueprint,
    current_app,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)
from sqlalchemy import func, select, text
from sqlalchemy.exc import SQLAlchemyError

from .models import PRIORITIES, STATUSES, Task, db
from .validation import validate_task_form

bp = Blueprint("tasks", __name__)

STATUS_FORM_ERROR = "Choose a valid status."


@bp.get("/")
def index():
    return redirect(url_for("tasks.list_tasks"))


@bp.get("/tasks")
def list_tasks():
    course = (request.args.get("course") or "").strip()
    status = (request.args.get("status") or "").strip()
    priority = (request.args.get("priority") or "").strip()

    # Unknown filter values are ignored rather than treated as matches.
    if status not in STATUSES:
        status = ""
    if priority not in PRIORITIES:
        priority = ""

    statement = select(Task)
    if course:
        statement = statement.where(Task.course == course)
    if status:
        statement = statement.where(Task.status == status)
    if priority:
        statement = statement.where(Task.priority == priority)

    tasks = db.session.execute(
        statement.order_by(Task.due_date.asc(), Task.id.asc())
    ).scalars().all()
    courses = db.session.execute(
        select(Task.course).distinct().order_by(Task.course.asc())
    ).scalars().all()
    counts = dict(
        db.session.execute(
            select(Task.status, func.count(Task.id)).group_by(Task.status)
        ).all()
    )
    stats = {
        "total": sum(counts.values()),
        "completed": counts.get("Completed", 0),
        "in_progress": counts.get("In Progress", 0),
        "pending": counts.get("To Do", 0),
    }

    return render_template(
        "tasks/list.html",
        tasks=tasks,
        courses=courses,
        stats=stats,
        filters={"course": course, "status": status, "priority": priority},
    )


@bp.get("/tasks/new")
def new_task():
    values = {"priority": "Medium", "status": "To Do"}
    return render_template("tasks/form.html", values=values, errors={}, task=None)


@bp.post("/tasks")
def create_task():
    values, errors = validate_task_form(request.form)

    if errors:
        return render_template(
            "tasks/form.html", values=values, errors=errors, task=None
        ), 400

    task = Task(**values)
    db.session.add(task)
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Failed to create task")
        return render_template(
            "tasks/form.html",
            values=values,
            errors={"_form": "The task could not be saved. Please try again."},
            task=None,
        ), 500

    return redirect(url_for("tasks.task_detail", task_id=task.id))


@bp.get("/tasks/<int:task_id>")
def task_detail(task_id):
    task = db.get_or_404(Task, task_id)
    return render_template("tasks/detail.html", task=task, status_error=None)


@bp.get("/tasks/<int:task_id>/delete")
def confirm_delete_task(task_id):
    task = db.get_or_404(Task, task_id)
    return render_template("tasks/delete.html", task=task)


@bp.post("/tasks/<int:task_id>/delete")
def delete_task(task_id):
    task = db.get_or_404(Task, task_id)
    db.session.delete(task)
    db.session.commit()
    return redirect(url_for("tasks.list_tasks"))


@bp.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
def edit_task(task_id):
    task = db.get_or_404(Task, task_id)

    if request.method == "GET":
        values = {
            "title": task.title,
            "course": task.course,
            "description": task.description or "",
            "due_date": task.due_date.isoformat(),
            "priority": task.priority,
            "status": task.status,
        }
        return render_template(
            "tasks/form.html", values=values, errors={}, task=task
        )

    values, errors = validate_task_form(request.form)
    if errors:
        return render_template(
            "tasks/form.html", values=values, errors=errors, task=task
        ), 400

    for field, value in values.items():
        setattr(task, field, value)

    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Failed to update task %s", task_id)
        return render_template("database_error.html"), 503

    return redirect(url_for("tasks.task_detail", task_id=task.id))


@bp.post("/tasks/<int:task_id>/status")
def update_status(task_id):
    task = db.get_or_404(Task, task_id)
    status = (request.form.get("status") or "").strip()

    if status not in STATUSES:
        return render_template(
            "tasks/detail.html", task=task, status_error=STATUS_FORM_ERROR
        ), 400

    task.status = status
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Failed to update status for task %s", task_id)
        return render_template("database_error.html"), 503

    return redirect(url_for("tasks.task_detail", task_id=task.id))


@bp.get("/health")
def health():
    try:
        # Also confirms the expected table exists, not just that the server
        # accepts connections.
        db.session.execute(text("SELECT 1 FROM tasks LIMIT 1"))
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Database health check failed")
        return jsonify(status="error", database="unavailable"), 503

    return jsonify(status="ok", database="connected")
