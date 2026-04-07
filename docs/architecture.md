# Architecture — TaskFlow

## Overview

TaskFlow is a task management system with enforced business rules.
The central design goal is: **invalid states must be impossible to represent.**

---

## System Layers

```
HTTP Request
     │
     ▼
┌─────────────┐
│   Routes    │  Parse input, return responses. No logic.
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Schemas    │  Marshmallow: validate structure & types before anything runs.
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Rules     │  All business invariants live here. Pure functions, no DB access.
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Services   │  Orchestrates: load → validate → enforce rules → write DB.
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Models    │  SQLAlchemy ORM models. Schema + serialization only.
└─────────────┘
```

---

## Rules Engine

Business rules are registered functions in `rules/task_rules.py`.

```python
RULES = [
    _rule_high_priority_needs_due_date,
    _rule_done_task_cannot_be_overdue,
    _rule_due_date_not_in_past_on_create,
    _rule_no_lowering_priority_on_in_progress,
]
```

Each rule is a pure function: `rule(task_data, existing_task) -> None | raise RuleViolationError`.

**Why this structure:**
- Rules can be unit-tested independently of Flask/DB
- Adding a rule = adding a function + appending to the list
- No rule logic is buried in services or routes

---

## Database

SQLite via SQLAlchemy ORM. SQLite was chosen because:
- Zero setup required to run the project
- Sufficient for demo-scale data
- Easy to swap for PostgreSQL (change `DATABASE_URL` env var — nothing else changes)

---

## Error Contract

All errors follow the same shape:
```json
{ "error": "MACHINE_READABLE_CODE", "message": "Human readable description." }
```

This makes errors machine-parseable by the frontend without string matching.

---

## Extension Points

| Feature            | How to add                                              |
|--------------------|---------------------------------------------------------|
| New business rule  | Add function to `rules/task_rules.py`, append to RULES |
| New model field    | Add column in `models/task.py`, add to schema          |
| New endpoint       | Add route in `routes/task_routes.py`                   |
| Auth               | Add Flask middleware; service layer is auth-agnostic   |
| Switch to Postgres | Set `DATABASE_URL=postgresql://...` in `.env`          |
