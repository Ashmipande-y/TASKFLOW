"""
Rules Engine
============
All business rules are defined here as pure functions.
Each rule raises a RuleViolationError with a descriptive code and message.
Rules are composed in `enforce_task_rules` — the single entry point
used by the service layer before any write to the database.

Adding a new rule:
1. Write a function `_rule_<name>(task_data, existing_task=None)`.
2. Call it inside `enforce_task_rules`.
Never put business logic in routes or services — only here.
"""

from datetime import date
from models.task import TaskStatus, TaskPriority


class RuleViolationError(Exception):
    """Raised when a business rule is violated."""

    def __init__(self, code: str, message: str):
        self.code = code
        self.message = message
        super().__init__(message)


# ---------------------------------------------------------------------------
# Individual rules
# ---------------------------------------------------------------------------


def _rule_high_priority_needs_due_date(task_data: dict, existing_task=None):
    """HIGH priority tasks must have a due date."""
    priority = task_data.get("priority") or (
        existing_task.priority if existing_task else None
    )
    due_date = task_data.get("due_date", ...)  # sentinel: not provided
    if due_date is ...:
        due_date = existing_task.due_date if existing_task else None

    if priority == TaskPriority.HIGH and due_date is None:
        raise RuleViolationError(
            code="HIGH_PRIORITY_REQUIRES_DUE_DATE",
            message="High priority tasks must have a due date.",
        )


def _rule_done_task_cannot_be_overdue(task_data: dict, existing_task=None):
    """Cannot mark a task DONE if its due date is in the past."""
    status = task_data.get("status") or (
        existing_task.status if existing_task else None
    )
    due_date = task_data.get("due_date", ...)
    if due_date is ...:
        due_date = existing_task.due_date if existing_task else None

    if status == TaskStatus.DONE and due_date and due_date < date.today():
        raise RuleViolationError(
            code="CANNOT_COMPLETE_OVERDUE_TASK",
            message="Cannot mark a task as done when its due date has already passed.",
        )


def _rule_due_date_not_in_past_on_create(task_data: dict, existing_task=None):
    """When creating a task, due date cannot be set in the past."""
    if existing_task is not None:
        return  # Only applies to creation
    due_date = task_data.get("due_date")
    if due_date and due_date < date.today():
        raise RuleViolationError(
            code="DUE_DATE_IN_PAST",
            message="Due date cannot be set to a date in the past.",
        )


def _rule_no_lowering_priority_on_in_progress(task_data: dict, existing_task=None):
    """Cannot lower priority to LOW while task is IN_PROGRESS."""
    if existing_task is None:
        return
    new_priority = task_data.get("priority")
    current_status = task_data.get("status", existing_task.status)
    if new_priority == TaskPriority.LOW and current_status == TaskStatus.IN_PROGRESS:
        raise RuleViolationError(
            code="CANNOT_LOWER_PRIORITY_WHILE_IN_PROGRESS",
            message="Cannot set priority to low while the task is in progress.",
        )


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

RULES = [
    _rule_high_priority_needs_due_date,
    _rule_done_task_cannot_be_overdue,
    _rule_due_date_not_in_past_on_create,
    _rule_no_lowering_priority_on_in_progress,
]


def enforce_task_rules(task_data: dict, existing_task=None):
    """
    Run all registered rules against the given task data.
    Raises RuleViolationError on the first violation found.
    `existing_task` is the current DB record when updating; None when creating.
    """
    for rule in RULES:
        rule(task_data, existing_task)
