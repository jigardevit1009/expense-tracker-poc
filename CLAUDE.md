# CLAUDE.md

Context for Claude Code sessions in this project.

## What this project is
A **learning POC**: an Expense & Finance Management System. The developer is learning **Python Core** by building it. They already know JavaScript, React, Node.js/Express, MySQL, and basic Java/Spring Boot. The finished POC will be shown to their team in a **30-minute demo**.

**Deadline: the whole POC must be finished before 25 Dec 2026** (24 Dec is the last working day; set on 14 Dec 2026, about 11 days for ~22 lessons). Keep the pace; if behind, cut in this order: Incomes module → reports down to 2 → JSON storage (use an in-memory dict) → slides. Never cut the core: models, decorators, generators, router, PostgreSQL with parameterized queries and transactions, error handling.

**Time available:** 4–5 hours per weekday; weekends optional (buffer only, use if behind by Fri 18 Dec). Lesson format from 14 Dec: combine sub-parts, one exercise + 2 questions per step, full explanations only for concepts new to Python.

**Schedule:** Mon 14 Step 2 · Tue 15 Steps 3–4 · Wed 16 Steps 5–6 · Thu 17 Steps 7–9 · Fri 18 Step 10 (router) · Sat/Sun 19–20 optional buffer / install PostgreSQL · Mon 21 Steps 11–13 · Tue 22 Steps 14–16 · Wed 23 Phase 5 · Thu 24 Phases 6–7 + rehearsal.

The full approved plan is in [documentation/00-project-plan.md](documentation/00-project-plan.md). It covers architecture, feature list, topic mapping, DB schema, endpoints, roadmap, and the demo agenda. Read it before starting a new step.

## Fixed decisions (do not change without asking)
- **Python only.** Node.js appears only in comparison tables and small snippets in explanations. Never create Node.js code, folders, or projects.
- **No framework:** no FastAPI, Flask, or Django. The HTTP API is built by hand with `http.server` (`ThreadingHTTPServer`), `json`, and `urllib.parse`. FastAPI was removed from the plan.
- **No `cli/` folder.** Phase 2 topics are built directly as `app/` layers and checked with unit tests (`unittest`).
- **Entry point:** `app/main.py`, run with `python -m app.main` (in Phase 3 it starts the HTTP server).
- **Database (Phase 4):** PostgreSQL + `psycopg` (v3) + `psycopg_pool`. Use parameterized queries only. Money is `Decimal` in Python and `NUMERIC(12,2)` in SQL, never `float`.
- **Reusable base routing:** `app/core/` is a generic mini framework (Router, `APIGroup`, decorators, Request/Response, central error handler, middleware). `BaseRepository` / `BaseCRUDService` make each new API a few small files.
- **Keep `core/` separable:** `app/core/` must never import from the rest of `app/` (standard library only, relative imports inside `core/`). Config such as port, host and body-size limit is passed in, not read from `app/config`. Generic errors (`AppError` etc.) live in or are imported by `core/`. Decision: build it inside `app/` for now, and **move it out to its own top-level package after the whole POC is finished** (not before).
- Only external dependencies: `psycopg[binary]`, `psycopg_pool`.

## Structure
`app/` holds: `main.py`, `core/`, `config/`, `routes/`, `controllers/`, `services/`, `models/`, `database/repositories/`, `utils/`, `exceptions/`, `validators/`.
Also: `tests/unit`, `tests/integration`, `logs/`, `data/` (JSON storage and CSV exports; git-ignored), and `documentation/`.

## Environment
- Windows. The developer uses **Command Prompt (cmd)**. Activate the venv with `.venv\Scripts\activate.bat` (PowerShell: `.\.venv\Scripts\Activate.ps1`).
- Python 3.14 from the Python Install Manager. Plain `pip` is **not** on PATH outside the venv, so use `python -m pip`.
- The venv is `.venv/` in the project root.

## How to teach (important)
- Simple English. Explain new concepts with Node.js/JavaScript comparisons.
- **One small step at a time.** Never generate the whole project or several steps at once.
- For each step: explain the concept → small code piece → line-by-line explanation, including what happens internally and why → have the developer run it → an exercise → 2-3 understanding-check questions. Wait for their answers before moving on.
- Explain the reason behind design decisions.
- Update `documentation/` as features are built (it feeds the team demo).

## Progress
- [x] Phase 1: Planning (approved)
- [x] Phase 2, Step 1: Project setup (structure, venv, `app/main.py`). Guide: [documentation/01-project-setup.md](documentation/01-project-setup.md)
- [x] Phase 2, Step 2: models (`Money` with operator overloading, `User`, `Expense` with `from_dict`/`to_dict`, `is_in_month`). Guide: [documentation/02-models.md](documentation/02-models.md)
- [x] Phase 2, Step 3: custom exceptions (`app/core/errors.py`: `AppError` → 400/401/404/409) and validators (`ExpenseValidator`, `UserValidator`). Guide: [documentation/03-exceptions-and-validators.md](documentation/03-exceptions-and-validators.md)
- [x] Phase 2, Step 4: JSON file storage (`app/database/file_store.py`, `FileExpenseStore` with create/find_all/find_by_id/update/delete). Guide: [documentation/04-json-file-storage.md](documentation/04-json-file-storage.md)
- [ ] **Next: Phase 2, Step 5: logging and decorators**
- [ ] Step 6: report calculations (map/filter/reduce, comprehensions, lambdas) + unit tests
- [ ] Step 7: generators (CSV export) and iterators (pagination)
- [ ] Phase 3: HTTP API · Phase 4: PostgreSQL · Phase 5: business features · Phase 6: testing · Phase 7: demo pack
- [ ] After the POC: move `app/core/` out to its own top-level package so other POCs can reuse it

Keep this Progress list updated when a step is finished.
