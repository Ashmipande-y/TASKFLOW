# claude.md — AI Agent Guidelines for TaskFlow

This file defines the rules and constraints for any AI agent (Claude, Copilot, etc.)
working on this codebase. These rules exist to protect system integrity and maintain
correctness as the system evolves.

---

## 1. Layer Responsibilities

The codebase is strictly layered. Each layer has a single responsibility.
Do not move logic between layers.

| Layer      | Location            | Responsibility                              |
|------------|---------------------|---------------------------------------------|
| Routes     | `routes/`           | Parse HTTP requests, return responses only  |
| Services   | `services/`         | Orchestrate: validate → enforce → persist   |
| Rules      | `rules/`            | All business logic and invariants           |
| Schemas    | `schemas/`          | Input structure and type validation         |
| Models     | `models/`           | Database schema and serialization only      |

**Rule**: Business logic MUST live in `rules/`. Routes and services must never contain
`if priority == 'high'` style conditions — those belong in `rules/task_rules.py`.

---

## 2. Adding a New Business Rule

When asked to add a rule (e.g., "tasks cannot be deleted after 30 days"):

1. Add a function `_rule_<name>(task_data, existing_task)` in `rules/task_rules.py`
2. Append it to the `RULES` list at the bottom of that file
3. Write at least two unit tests in `tests/test_rules.py`:
   - One that confirms the rule fires when violated
   - One that confirms valid data passes through
4. Do NOT modify the route or service layer for rule changes

---

## 3. Input Validation

- All external input (request bodies) MUST be validated through Marshmallow schemas
- Never access `request.json["field"]` directly in a route without schema validation
- Schema errors must surface as `{"error": "VALIDATION_ERROR", "message": "..."}` responses
- Required fields must be declared with `required=True`, not checked imperatively

---

## 4. Error Handling

- Use `RuleViolationError` (in `rules/`) for business rule failures
- Use `ServiceError` (in `services/`) for service-layer failures (not found, etc.)
- Routes catch `ServiceError` and return structured JSON — do not add bare `try/except` in routes
- Never return raw Python exception messages to the client
- All error responses must follow: `{"error": "<CODE>", "message": "<human message>"}`

---

## 5. Testing Requirements

Every change must have tests. Minimum bar:

- New rule → 2 unit tests in `test_rules.py`
- New endpoint → integration test in `test_api.py`
- Bug fix → a regression test proving the bug cannot recur

Do not delete or skip existing tests. If a test fails after a change, fix the code,
not the test (unless the test itself is incorrect).

---

## 6. What AI Must NOT Do

- **Do not add auth middleware** without explicit instruction — scope is uncontrolled
- **Do not change the DB schema** (add/remove columns) without explicit instruction
- **Do not add new dependencies** to `requirements.txt` without explicit instruction
- **Do not add logic to routes** that belongs in services or rules
- **Do not use `SELECT *`** or bypass the ORM layer with raw SQL unless instructed
- **Do not disable CORS** or loosen security constraints without explicit instruction
- **Do not silently swallow exceptions** — always log or re-raise

---

## 7. Code Style

- Functions should do one thing
- Prefer explicit over implicit
- Name variables and functions clearly; avoid abbreviations in critical logic
- Add a docstring to any function with non-obvious behavior
- All logging must use `logger = logging.getLogger(__name__)` — not `print()`

---

## 8. AI Usage Disclosure

This project was built with Claude (Anthropic) as an AI pair programmer.
All generated code was reviewed against:
- Correctness (does it do what the spec says?)
- Rule isolation (is logic in the right layer?)
- Test coverage (is the behavior verifiable?)
- Security (are there injection or bypass risks?)

