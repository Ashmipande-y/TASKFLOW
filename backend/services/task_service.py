"""
Task Service
============
Orchestrates validation, rule enforcement, and database access.
Routes call this layer; they never touch the DB directly.
"""

import logging
from datetime import datetime, timezone

from extensions import db
from models.task import Task
from rules.task_rules import enforce_task_rules, RuleViolationError
from schemas.task_schema import CreateTaskSchema, UpdateTaskSchema
from marshmallow import ValidationError

logger = logging.getLogger(__name__)

_create_schema = CreateTaskSchema()
_update_schema = UpdateTaskSchema()


class ServiceError(Exception):
    """Raised for validation or rule failures; carries a user-facing message."""

    def __init__(self, code: str, message: str, status_code: int = 400):
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(message)


def get_all_tasks(filters: dict | None = None) -> list[Task]:
    """Fetch tasks from DB with optional filtering and search."""
    query = Task.query
    if filters:
        # Filter by discrete status or priority
        if status := filters.get("status"):
            query = query.filter_by(status=status)
        if priority := filters.get("priority"):
            query = query.filter_by(priority=priority)
        if category := filters.get("category"):
            query = query.filter_by(category=category)
        
        # Search by keyword in title or description
        if search := filters.get("search"):
            query = query.filter(
                (Task.title.ilike(f"%{search}%")) | (Task.description.ilike(f"%{search}%"))
            )
    
    # Always return newest tasks first
    tasks = query.order_by(Task.created_at.desc()).all()
    logger.info("Fetched %d tasks (filters=%s)", len(tasks), filters)
    return tasks


def get_task_by_id(task_id: int) -> Task:
    task = db.session.get(Task, task_id)
    if not task:
        logger.warning("Task %d not found", task_id)
        raise ServiceError("TASK_NOT_FOUND", f"Task {task_id} not found.", 404)
    return task


def create_task(raw_data: dict) -> Task:
    try:
        data = _create_schema.load(raw_data)
    except ValidationError as exc:
        flat = _flatten_errors(exc.messages)
        logger.warning("Schema validation failed on create: %s", flat)
        raise ServiceError("VALIDATION_ERROR", flat)

    try:
        enforce_task_rules(data)
    except RuleViolationError as exc:
        logger.warning("Rule violation on create: %s", exc.code)
        raise ServiceError(exc.code, exc.message)

    task = Task(**data)
    db.session.add(task)
    db.session.commit()
    logger.info("Created task id=%d title=%r", task.id, task.title)
    return task


def update_task(task_id: int, raw_data: dict) -> Task:
    task = get_task_by_id(task_id)

    try:
        data = _update_schema.load(raw_data)
    except ValidationError as exc:
        flat = _flatten_errors(exc.messages)
        logger.warning("Schema validation failed on update task %d: %s", task_id, flat)
        raise ServiceError("VALIDATION_ERROR", flat)

    try:
        enforce_task_rules(data, existing_task=task)
    except RuleViolationError as exc:
        logger.warning("Rule violation on update task %d: %s", task_id, exc.code)
        raise ServiceError(exc.code, exc.message)

    for field, value in data.items():
        setattr(task, field, value)
    task.updated_at = datetime.now(timezone.utc)
    db.session.commit()
    logger.info("Updated task id=%d fields=%s", task_id, list(data.keys()))
    return task


def delete_task(task_id: int) -> None:
    task = get_task_by_id(task_id)
    db.session.delete(task)
    db.session.commit()
    logger.info("Deleted task id=%d", task_id)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _flatten_errors(messages: dict) -> str:
    parts = []
    for field, errors in messages.items():
        if isinstance(errors, list):
            parts.append(f"{field}: {'; '.join(errors)}")
        else:
            parts.append(f"{field}: {errors}")
    return " | ".join(parts)
