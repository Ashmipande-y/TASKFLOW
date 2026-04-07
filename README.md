# TaskFlow

A minimal task management system with a rules engine that enforces business invariants.

**Stack:** Python + Flask · React · SQLite (via SQLAlchemy)

---

## Quick Start

### Backend

```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python run.py
# API running at http://localhost:5000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# UI running at http://localhost:5173
```

---

## Running Tests

```bash
cd backend
python -m pytest tests/ -v
```

27 tests across two suites — unit tests for the rules engine (no DB required) and
integration tests for the full API.

---

## Key Technical Decisions

### 1. Strict Layering

The codebase is split into four layers: Routes → Schemas → Rules → Services → Models.
Each layer has one job. Business logic never appears in routes or models.
This means adding a feature doesn't require understanding the whole system — only the relevant layer.

### 2. Rules Engine

All business invariants live in `rules/task_rules.py` as pure, registered functions.

Current rules:
- High priority tasks must have a due date
- Cannot mark a task done when its due date has passed
- Due dates cannot be set in the past when creating a task
- Cannot lower priority to LOW while a task is in progress

Each rule is testable without Flask or a database. New rules are added by writing a function and appending it to the `RULES` list — no other code changes required.

### 3. Marshmallow Schemas

All external input is validated through Marshmallow schemas before reaching the rules engine or database. Invalid structure (wrong types, missing fields, blank titles) is rejected at the schema boundary with a structured error response.

### 4. Structured Error Responses

All errors follow a machine-readable format:
```json
{ "error": "HIGH_PRIORITY_REQUIRES_DUE_DATE", "message": "High priority tasks must have a due date." }
```

The frontend doesn't need to parse error messages — it can branch on `error` codes.

### 5. SQLite (swappable)

SQLite requires zero setup and is appropriate for this scope. Switching to PostgreSQL requires only setting the `DATABASE_URL` environment variable. No application code changes.

---

## Deployment (on Render)

### 1. Backend (Flask)
- **Service Type**: Web Service
- **Environment**: Python
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `gunicorn "app:create_app()"` (from the `backend` directory)
- **Environment Variables**:
  - `PYTHON_VERSION`: `3.14.0` (or your local version)
  - `FRONTEND_URL`: Your deployed frontend URL (e.g., `https://taskflow-ui.onrender.com`)

### 2. Frontend (React/Vite)
- **Service Type**: Static Site
- **Build Command**: `npm install && npm run build`
- **Publish Directory**: `dist` (from the `frontend` directory)
- **Environment Variables**:
  - `VITE_API_URL`: Your deployed backend URL + `/api` (e.g., `https://taskflow-api.onrender.com/api`)

---

## AI Usage

Claude (Anthropic) was used as an AI pair programmer throughout this project.

**What AI generated:**
- Initial scaffolding of the layered folder structure
- Marshmallow schema definitions
- Route handlers and service methods
- Test cases for rules and API endpoints

**How it was verified:**
- Every generated rule was traced against the spec to confirm correct behavior
- Tests were run immediately after each generation step
- Generated code that introduced logic into the wrong layer was refactored
- The rules engine was written with explicit separation to make AI-generated additions safe and auditable

**AI guidance file:** `docs/claude.md` defines the constraints given to the AI agent.

---

## Tradeoffs & Weaknesses

| Area | Tradeoff |
|------|----------|
| Auth | Not implemented — out of scope. Adding it requires only middleware; the service layer is auth-agnostic. |
| Rules ordering | Rules run sequentially and stop at first violation. Composing conflicting rules requires care. |
| SQLite concurrency | SQLite has write locking; fine for this scale, would need Postgres for multi-user load. |
| No pagination | Task list returns all records; acceptable for demo, needs pagination at scale. |

---

## Project Structure

```
taskflow/
├── backend/
│   ├── app.py              # Application factory
│   ├── run.py              # Entry point
│   ├── extensions.py       # SQLAlchemy singleton
│   ├── models/             # ORM models
│   ├── schemas/            # Marshmallow validation
│   ├── rules/              # Business rules engine
│   ├── services/           # Orchestration layer
│   ├── routes/             # HTTP handlers
│   └── tests/              # pytest suites
├── frontend/
│   └── src/
│       ├── api/            # Fetch client
│       ├── components/     # Reusable UI components
│       └── pages/          # Route-level views
└── docs/
    ├── architecture.md
    └── claude.md           # AI guidance constraints
```
