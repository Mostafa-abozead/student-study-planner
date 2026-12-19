import asyncio
import hashlib
import os
import secrets
from datetime import datetime, timedelta, timezone

from flask_login import current_user, login_required
from flask import (
    Blueprint,
    abort,
    current_app,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)
from sqlalchemy import func, select, text
from sqlalchemy.exc import SQLAlchemyError

from .models import MCPAccessToken, PRIORITIES, STATUSES, Task, TaskAttachment, db
from .storage import (
    AttachmentStorageError,
    AttachmentValidationError,
    S3ConfigurationError,
    generate_download_url,
    load_s3_settings,
    read_attachment,
    restore_attachment,
    upload_attachment as upload_to_s3,
    validate_attachment_upload,
)
from .validation import validate_task_form
from .task_service import create_task_for_user, update_task_for_user

bp = Blueprint("tasks", __name__)


def get_owned_task(task_id):
    task = db.session.execute(
        select(Task).where(Task.id == task_id, Task.user_id == current_user.id)
    ).scalar_one_or_none()
    if task is None:
        abort(404)
    return task


@bp.before_request
def require_student_login():
    if request.endpoint == "tasks.health":
        return None
    if not current_user.is_authenticated:
        return redirect(url_for("auth.login", next=request.url))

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

    statement = select(Task).where(Task.user_id == current_user.id)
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
        select(Task.course).where(Task.user_id == current_user.id).distinct().order_by(Task.course.asc())
    ).scalars().all()
    counts = dict(
        db.session.execute(
            select(Task.status, func.count(Task.id)).where(Task.user_id == current_user.id).group_by(Task.status)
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

    try:
        task = create_task_for_user(current_user.id, request.form)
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
    task = get_owned_task(task_id)
    return render_template(
        "tasks/detail.html",
        task=task,
        status_error=None,
        attachment_error=None,
    )


@bp.post("/tasks/<int:task_id>/attachments")
def upload_task_attachment(task_id):
    task = get_owned_task(task_id)

    try:
        settings = load_s3_settings(current_app.config)
    except S3ConfigurationError as error:
        current_app.logger.warning("Attachment upload blocked: %s", error)
        return render_template(
            "tasks/detail.html",
            task=task,
            status_error=None,
            attachment_error=str(error),
        ), 503

    try:
        data, filename, content_type = validate_attachment_upload(
            request.files.get("attachment"), settings.max_upload_bytes
        )
    except AttachmentValidationError as error:
        return render_template(
            "tasks/detail.html",
            task=task,
            status_error=None,
            attachment_error=str(error),
        ), 400

    attachment = task.attachment
    previous_object = None
    if attachment is not None:
        try:
            previous_data, previous_content_type = read_attachment(
                settings, attachment.object_key
            )
        except AttachmentStorageError:
            current_app.logger.exception(
                "Failed to read existing attachment for task %s", task_id
            )
            return render_template(
                "tasks/detail.html",
                task=task,
                status_error=None,
                attachment_error=(
                    "The existing attachment could not be read, so it was not "
                    "replaced. Please try again."
                ),
            ), 503
        previous_object = (
            attachment.object_key,
            previous_data,
            previous_content_type or attachment.content_type,
        )

    try:
        object_key = upload_to_s3(settings, task.id, data, content_type)
    except AttachmentStorageError:
        current_app.logger.exception(
            "Failed to upload attachment for task %s", task_id
        )
        return render_template(
            "tasks/detail.html",
            task=task,
            status_error=None,
            attachment_error=(
                "The attachment could not be uploaded. Please try again."
            ),
        ), 503

    if attachment is None:
        attachment = TaskAttachment(task_id=task.id)
        db.session.add(attachment)
    attachment.object_key = object_key
    attachment.original_filename = filename
    attachment.content_type = content_type
    attachment.size_bytes = len(data)

    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception(
            "Failed to save attachment metadata for task %s", task_id
        )
        if previous_object is not None:
            previous_key, previous_data, previous_content_type = previous_object
            try:
                restore_attachment(
                    settings,
                    previous_key,
                    previous_data,
                    previous_content_type,
                )
            except AttachmentStorageError:
                current_app.logger.exception(
                    "Failed to restore previous S3 attachment for task %s; "
                    "S3 object content may differ from retained metadata",
                    task_id,
                )
                attachment_error = (
                    "The attachment could not be saved, and the previous "
                    "attachment could not be restored. Please try again."
                )
            else:
                attachment_error = (
                    "The attachment could not be saved. The previous "
                    "attachment was restored. Please try again."
                )
            return render_template(
                "tasks/detail.html",
                task=task,
                status_error=None,
                attachment_error=attachment_error,
            ), 503

        current_app.logger.warning(
            "Attachment metadata commit failed after first-time S3 upload for "
            "task %s; object %s may be orphaned because S3 deletion is not "
            "permitted",
            task_id,
            object_key,
        )
        return render_template(
            "tasks/detail.html",
            task=task,
            status_error=None,
            attachment_error=(
                "The attachment could not be saved. Please try again."
            ),
        ), 503

    return redirect(url_for("tasks.task_detail", task_id=task.id))


@bp.get("/tasks/<int:task_id>/attachment")
def download_task_attachment(task_id):
    task = get_owned_task(task_id)
    attachment = task.attachment
    if attachment is None:
        abort(404)

    try:
        settings = load_s3_settings(current_app.config)
    except S3ConfigurationError as error:
        current_app.logger.warning("Attachment download blocked: %s", error)
        return render_template(
            "tasks/detail.html",
            task=task,
            status_error=None,
            attachment_error=str(error),
        ), 503

    try:
        download_url = generate_download_url(
            settings,
            attachment.object_key,
            attachment.original_filename,
            attachment.content_type,
        )
    except AttachmentStorageError:
        current_app.logger.exception(
            "Failed to generate attachment download URL for task %s", task_id
        )
        return render_template(
            "tasks/detail.html",
            task=task,
            status_error=None,
            attachment_error=(
                "The attachment could not be downloaded. Please try again."
            ),
        ), 503

    return redirect(download_url)


@bp.get("/tasks/<int:task_id>/delete")
def confirm_delete_task(task_id):
    task = get_owned_task(task_id)
    return render_template("tasks/delete.html", task=task)


@bp.post("/tasks/<int:task_id>/delete")
def delete_task(task_id):
    task = get_owned_task(task_id)
    db.session.delete(task)
    db.session.commit()
    return redirect(url_for("tasks.list_tasks"))


@bp.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
def edit_task(task_id):
    task = get_owned_task(task_id)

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

    try:
        task = update_task_for_user(current_user.id, task_id, request.form)
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Failed to update task %s", task_id)
        return render_template("database_error.html"), 503

    return redirect(url_for("tasks.task_detail", task_id=task.id))


@bp.post("/tasks/<int:task_id>/status")
def update_status(task_id):
    task = get_owned_task(task_id)
    status = (request.form.get("status") or "").strip()

    if status not in STATUSES:
        return render_template(
            "tasks/detail.html", task=task, status_error=STATUS_FORM_ERROR
        ), 400

    try:
        update_task_for_user(current_user.id, task_id, {"status": status})
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Failed to update status for task %s", task_id)
        return render_template("database_error.html"), 503

    return redirect(url_for("tasks.task_detail", task_id=task.id))


@bp.get("/assistant")
def assistant_page():
    return render_template("assistant.html")


@bp.post("/api/assistant/chat")
def assistant_chat():
    payload = request.get_json(silent=True) or {}
    prompt = payload.get("prompt")

    if not isinstance(prompt, str) or not prompt.strip():
        return jsonify(error="Write a message before sending."), 400
    prompt = prompt.strip()
    if len(prompt) > 6000:
        return jsonify(error="Please keep the conversation under 6,000 characters."), 400

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return jsonify(
            error="The AI assistant is not configured yet. An administrator must add the Google Gemini API key to the server environment."
        ), 503

    raw_token = secrets.token_urlsafe(32)
    token_record = MCPAccessToken(
        user_id=current_user.id,
        token_hash=hashlib.sha256(raw_token.encode("utf-8")).hexdigest(),
        name="Website AI Chat",
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=10),
    )
    db.session.add(token_record)
    db.session.commit()

    try:
        from mcp_server.agent import run_agent

        answer = asyncio.run(
            run_agent(
                prompt=prompt,
                token=raw_token,
                server_url=os.environ.get("MCP_SERVER_URL", "http://mcp:8001/mcp"),
                api_key=api_key,
                model=os.environ.get("GEMINI_MODEL", "gemini-3.8-flash"),
            )
        )
        return jsonify(reply=answer)
    except Exception:
        current_app.logger.exception("Website AI assistant request failed")
        return jsonify(
            error="The AI assistant could not complete that request. Please try again."
        ), 502
    finally:
        try:
            token_record = db.session.get(MCPAccessToken, token_record.id)
            if token_record is not None and token_record.revoked_at is None:
                token_record.revoked_at = datetime.now(timezone.utc)
                db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            current_app.logger.exception("Failed to revoke temporary website MCP token")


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
