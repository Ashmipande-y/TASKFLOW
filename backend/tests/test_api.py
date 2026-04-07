"""
Integration tests for the Task API.
These spin up the full Flask app with an in-memory SQLite DB.
"""

import json
import pytest
from datetime import date, timedelta


def tomorrow():
    return (date.today() + timedelta(days=1)).isoformat()

def yesterday():
    return (date.today() - timedelta(days=1)).isoformat()


def post_task(client, **kwargs):
    payload = {"title": "Test Task", "priority": "medium", **kwargs}
    return client.post(
        "/api/tasks",
        data=json.dumps(payload),
        content_type="application/json",
    )


# ── Create ───────────────────────────────────────────────────────────────────

def test_create_task_success(client):
    res = post_task(client)
    assert res.status_code == 201
    data = res.get_json()
    assert data["title"] == "Test Task"
    assert data["status"] == "pending"


def test_create_task_missing_title(client):
    res = client.post(
        "/api/tasks",
        data=json.dumps({"priority": "medium"}),
        content_type="application/json",
    )
    assert res.status_code == 400
    assert res.get_json()["error"] == "VALIDATION_ERROR"


def test_create_task_blank_title(client):
    res = post_task(client, title="   ")
    assert res.status_code == 400


def test_create_high_priority_without_due_date_fails(client):
    res = post_task(client, priority="high")
    assert res.status_code == 400
    assert res.get_json()["error"] == "HIGH_PRIORITY_REQUIRES_DUE_DATE"


def test_create_high_priority_with_due_date_succeeds(client):
    res = post_task(client, priority="high", due_date=tomorrow())
    assert res.status_code == 201


def test_create_task_with_past_due_date_fails(client):
    res = post_task(client, due_date=yesterday())
    assert res.status_code == 400
    assert res.get_json()["error"] == "DUE_DATE_IN_PAST"


def test_create_task_invalid_priority(client):
    res = post_task(client, priority="urgent")
    assert res.status_code == 400


# ── List & Get ───────────────────────────────────────────────────────────────

def test_list_tasks_empty(client):
    res = client.get("/api/tasks")
    assert res.status_code == 200
    assert res.get_json() == []


def test_list_tasks_returns_created(client):
    post_task(client)
    post_task(client, title="Second Task")
    res = client.get("/api/tasks")
    assert len(res.get_json()) == 2


def test_get_task_by_id(client):
    created = post_task(client).get_json()
    res = client.get(f"/api/tasks/{created['id']}")
    assert res.status_code == 200
    assert res.get_json()["id"] == created["id"]


def test_get_task_not_found(client):
    res = client.get("/api/tasks/9999")
    assert res.status_code == 404


# ── Update ───────────────────────────────────────────────────────────────────

def test_update_task_title(client):
    task = post_task(client).get_json()
    res = client.patch(
        f"/api/tasks/{task['id']}",
        data=json.dumps({"title": "Updated Title"}),
        content_type="application/json",
    )
    assert res.status_code == 200
    assert res.get_json()["title"] == "Updated Title"


def test_cannot_mark_overdue_task_done(client):
    # Create a task first, then manually manipulate — we update status to done
    # with a past due date. We use an update to sneak in the overdue date.
    task = post_task(client).get_json()
    # First patch due_date to yesterday (allowed on update)
    client.patch(
        f"/api/tasks/{task['id']}",
        data=json.dumps({"due_date": yesterday()}),
        content_type="application/json",
    )
    # Now try to mark done
    res = client.patch(
        f"/api/tasks/{task['id']}",
        data=json.dumps({"status": "done"}),
        content_type="application/json",
    )
    assert res.status_code == 400
    assert res.get_json()["error"] == "CANNOT_COMPLETE_OVERDUE_TASK"


# ── Delete ───────────────────────────────────────────────────────────────────

def test_delete_task(client):
    task = post_task(client).get_json()
    res = client.delete(f"/api/tasks/{task['id']}")
    assert res.status_code == 200
    assert client.get(f"/api/tasks/{task['id']}").status_code == 404


def test_delete_nonexistent_task(client):
    res = client.delete("/api/tasks/9999")
    assert res.status_code == 404


# ── Filter ───────────────────────────────────────────────────────────────────

def test_filter_by_status(client):
    post_task(client, title="Pending task")
    task2 = post_task(client, title="Done task", due_date=tomorrow()).get_json()
    client.patch(
        f"/api/tasks/{task2['id']}",
        data=json.dumps({"status": "done"}),
        content_type="application/json",
    )
    res = client.get("/api/tasks?status=done")
    results = res.get_json()
    assert all(t["status"] == "done" for t in results)


# ── Health ───────────────────────────────────────────────────────────────────

def test_health_check(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.get_json()["status"] == "ok"
