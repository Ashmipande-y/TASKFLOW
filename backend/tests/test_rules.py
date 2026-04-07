"""
Unit tests for the rules engine.
These tests have NO database or Flask involvement — pure logic.
"""

import pytest
from datetime import date, timedelta
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from rules.task_rules import enforce_task_rules, RuleViolationError


# ── Helper ───────────────────────────────────────────────────────────────────

def tomorrow():
    return date.today() + timedelta(days=1)

def yesterday():
    return date.today() - timedelta(days=1)


# ── Rule: high priority needs due date ───────────────────────────────────────

def test_high_priority_requires_due_date():
    with pytest.raises(RuleViolationError) as exc_info:
        enforce_task_rules({"priority": "high", "due_date": None})
    assert exc_info.value.code == "HIGH_PRIORITY_REQUIRES_DUE_DATE"


def test_high_priority_with_due_date_passes():
    enforce_task_rules({"priority": "high", "due_date": tomorrow()})  # no error


def test_medium_priority_without_due_date_passes():
    enforce_task_rules({"priority": "medium", "due_date": None})


# ── Rule: done task cannot be overdue ────────────────────────────────────────

def test_cannot_mark_overdue_task_as_done():
    with pytest.raises(RuleViolationError) as exc_info:
        enforce_task_rules({"status": "done", "due_date": yesterday()})
    assert exc_info.value.code == "CANNOT_COMPLETE_OVERDUE_TASK"


def test_can_mark_future_task_as_done():
    enforce_task_rules({"status": "done", "due_date": tomorrow()})


def test_can_mark_task_done_with_no_due_date():
    enforce_task_rules({"status": "done", "due_date": None})


# ── Rule: due date not in past on create ─────────────────────────────────────

def test_create_with_past_due_date_fails():
    with pytest.raises(RuleViolationError) as exc_info:
        enforce_task_rules({"due_date": yesterday()}, existing_task=None)
    assert exc_info.value.code == "DUE_DATE_IN_PAST"


def test_update_with_past_due_date_allowed():
    """Updating due date to past is not blocked (task may have slipped)."""

    class FakeTask:
        priority = "low"
        status = "pending"
        due_date = None

    # Should NOT raise — rule only applies on create
    enforce_task_rules({"due_date": yesterday()}, existing_task=FakeTask())


# ── Rule: no lowering priority while in-progress ─────────────────────────────

def test_cannot_lower_to_low_while_in_progress():
    class FakeTask:
        priority = "high"
        status = "in_progress"
        due_date = tomorrow()

    with pytest.raises(RuleViolationError) as exc_info:
        enforce_task_rules({"priority": "low"}, existing_task=FakeTask())
    assert exc_info.value.code == "CANNOT_LOWER_PRIORITY_WHILE_IN_PROGRESS"


def test_can_lower_priority_when_pending():
    class FakeTask:
        priority = "high"
        status = "pending"
        due_date = tomorrow()

    enforce_task_rules({"priority": "low"}, existing_task=FakeTask())
