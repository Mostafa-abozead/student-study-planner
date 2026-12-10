from datetime import date

from .models import PRIORITIES, STATUSES

TITLE_MAX_LENGTH = 200
COURSE_MAX_LENGTH = 120
DESCRIPTION_MAX_LENGTH = 5000


def validate_task_form(form):
    """Validate a create/update task form.

    Returns a tuple of cleaned values and a dict of field errors. The cleaned
    values are only safe to persist when the error dict is empty.
    """
    values = {
        "title": (form.get("title") or "").strip(),
        "course": (form.get("course") or "").strip(),
        "description": (form.get("description") or "").strip(),
        "due_date": (form.get("due_date") or "").strip(),
        "priority": (form.get("priority") or "").strip(),
        "status": (form.get("status") or "").strip(),
    }
    errors = {}

    if not values["title"]:
        errors["title"] = "Title is required."
    elif len(values["title"]) > TITLE_MAX_LENGTH:
        errors["title"] = f"Title must be {TITLE_MAX_LENGTH} characters or fewer."

    if not values["course"]:
        errors["course"] = "Course is required."
    elif len(values["course"]) > COURSE_MAX_LENGTH:
        errors["course"] = f"Course must be {COURSE_MAX_LENGTH} characters or fewer."

    if len(values["description"]) > DESCRIPTION_MAX_LENGTH:
        errors["description"] = (
            f"Description must be {DESCRIPTION_MAX_LENGTH} characters or fewer."
        )

    if not values["due_date"]:
        errors["due_date"] = "Due date is required."
    else:
        try:
            parsed_due_date = date.fromisoformat(values["due_date"])
        except ValueError:
            errors["due_date"] = "Enter a valid due date in YYYY-MM-DD format."
        else:
            values["due_date"] = parsed_due_date

    if values["priority"] not in PRIORITIES:
        errors["priority"] = "Choose a valid priority."

    if values["status"] not in STATUSES:
        errors["status"] = "Choose a valid status."

    return values, errors
