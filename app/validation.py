from typing import Dict, Any, Tuple


ALLOWED_STATUS = {"todo", "in_progress", "done"}


def validate_task_create(data: Dict[str, Any]) -> Tuple[bool, str]:
    title = data.get("title")
    if not isinstance(title, str) or not (1 <= len(title) <= 120):
        return False, "title must be a non-empty string up to 120 chars"

    status = data.get("status", "todo")
    if status not in ALLOWED_STATUS:
        return False, "status must be one of: todo, in_progress, done"

    priority = data.get("priority", 3)
    try:
        p = int(priority)
    except Exception:
        return False, "priority must be an integer between 1 and 5"
    if not (1 <= p <= 5):
        return False, "priority must be between 1 and 5"

    due_date = data.get("due_date")
    if due_date is not None and not isinstance(due_date, str):
        return False, "due_date must be an ISO date string YYYY-MM-DD or null"

    description = data.get("description")
    if description is not None and not isinstance(description, str):
        return False, "description must be a string or null"

    return True, ""


def validate_task_update(data: Dict[str, Any]) -> Tuple[bool, str]:
    # All fields optional, but if present must be valid
    if "title" in data:
        title = data["title"]
        if not isinstance(title, str) or not (1 <= len(title) <= 120):
            return False, "title must be a non-empty string up to 120 chars"
    if "status" in data:
        if data["status"] not in ALLOWED_STATUS:
            return False, "status must be one of: todo, in_progress, done"
    if "priority" in data:
        try:
            p = int(data["priority"])
        except Exception:
            return False, "priority must be an integer between 1 and 5"
        if not (1 <= p <= 5):
            return False, "priority must be between 1 and 5"
    if "due_date" in data and data["due_date"] is not None and not isinstance(data["due_date"], str):
        return False, "due_date must be an ISO date string YYYY-MM-DD or null"
    if "description" in data and data["description"] is not None and not isinstance(data["description"], str):
        return False, "description must be a string or null"
    return True, ""


