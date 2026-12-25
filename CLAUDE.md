# CLAUDE.md

Context for Claude Code sessions in this project.

## What this project is
A **learning POC**: an Expense & Finance Management System. The developer is learning **Python Core** by building it. They already know JavaScript, React, Node.js/Express, MySQL, and basic Java/Spring Boot. The finished POC will be shown to their team in a **60-minute demo** (changed from 30 min on 22 Dec; agenda in [documentation/demo-plan-60min.md](documentation/demo-plan-60min.md)).

**Deadline: the whole POC must be finished before 25 Dec 2026** (24 Dec is the last working day; set on 14 Dec 2026, about 11 days for ~22 lessons). Keep the pace; if behind, cut in this order: Incomes module → reports down to 2 → JSON storage (use an in-memory dict) → slides. Never cut the core: models, decorators, generators, router, PostgreSQL with parameterized queries and transactions, error handling.

**Time available:** 4–5 hours per weekday; weekends optional (buffer only, use if behind by Fri 18 Dec). Lesson format from 14 Dec: combine sub-parts, one exercise + 2 questions per step, full explanations only for concepts new to Python.

**Update 24 Dec:** Steps 13–16 slipped on Wed 23 (only Step 13 files written). The demo is **after the holidays** (exact date not set yet), so the cut order is not applied. Thu 24: finish Step 13 (run schema/seed) + Steps 14–16 (PostgreSQL core). After the holidays: Phase 5 (Users, Categories with 409, Reports, CSV endpoint, health; Incomes last), Phase 6 tests, Phase 7 demo pack + rehearsal. Ask for the demo date to plan the remaining days.

**Old schedule (revised 22 Dec; developer chose to keep the full scope and deadline, with longer days):** Mon 21 Steps 5B–9 (done) · Tue 22 Step 10 (router) + Step 11 (Expenses CRUD over HTTP, file store) + Step 12 if time · Wed 23 Steps 13–16 (PostgreSQL; install it before starting) · Thu 24 Phase 5 essentials + Phase 6 tests + Phase 7 demo pack + rehearsal. If Wed slips, apply the cut order above.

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
`app/` holds: `main.py`, `core/`, `config/`, `routes/` (route functions are the controllers), `services/`, `models/`, `database/repositories/`, `utils/`, `validators/`. (`controllers/`, `exceptions/` and `hello_routes.py` were removed in the 25 Dec clean-up; errors live in `core/errors.py`.)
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
- [x] Phase 2, Step 5: logging (`app/utils/logger.py`) and `@log_execution_time` (`app/utils/decorators.py`, applied to `FileExpenseStore.create/find_all`). Guide: [documentation/05-logging-and-decorators.md](documentation/05-logging-and-decorators.md)
- [x] Phase 2, Step 6: reports (`app/services/report_service.py`) + unit tests (`tests/unit/test_money.py`, `test_reports.py`; 9 tests OK). Guide: [documentation/06-reports-and-unit-tests.md](documentation/06-reports-and-unit-tests.md)
- [x] Phase 2, Step 7: generators (`app/services/export_service.py` CSV export, `report_service.expenses_in_month`; 10 tests OK). The `Page` iterator lesson was dropped on 21 Dec to save time; pagination will use list slicing in the API. Guide: [documentation/07-generators-and-csv-export.md](documentation/07-generators-and-csv-export.md)
- [x] **Phase 2 complete (21 Dec).**
- [x] Phase 3, Step 8: first `http.server` in `app/main.py` (`HelloHandler` with `do_GET` / `do_POST` echo, `ThreadingHTTPServer`, logging override). Guide: [documentation/08-first-http-server.md](documentation/08-first-http-server.md)
- [x] Phase 3, Step 9: `Request` / `Response` in `app/core/` (`urlsplit` + `parse_qs`, lazy `json()`, `max_body_bytes` → 413 `PayloadTooLargeError`, `json.dumps(default=str)`), central `except AppError` in `HelloHandler._handle`. Guide: [documentation/09-request-response.md](documentation/09-request-response.md)
- [x] Phase 3, Step 10: generic Router (`app/core/router.py`: `{id:int}` → regex named groups, `APIGroup` + `@group.get/post/put/delete`, 404/405 with `Allow`), `app/core/handler.py` (`make_handler(router, max_body_bytes)`, `AppError` → 4xx, other exceptions → logged 500), `app/routes/hello_routes.py` test routes, `main.build_router()`. Middleware chain not built (deferred; add only if time). Guide: [documentation/10-router.md](documentation/10-router.md)
- [x] Phase 3, Step 11: Expenses CRUD over HTTP (`app/services/expense_service.py` with injected store, `app/routes/expense_routes.py` (route functions are the controllers; `controllers/` unused), `do_PATCH` → JSON 405). Expenses instead of Users/Categories because the store and validator existed. Guide: [documentation/11-expenses-crud-api.md](documentation/11-expenses-crud-api.md)
- [x] Phase 3, Step 12: query params (`Request.get_int` in core; `page`/`size` (max 100) with list slicing; filters `category_id`, `user_id`, `month=YYYY-MM`; response `{"data", "count", "page", "pages", "size", "total"}`). Guide: [documentation/12-query-params-pagination.md](documentation/12-query-params-pagination.md)
- [x] **Phase 3 complete (22 Dec).**
- [x] Phase 4, Step 13: PostgreSQL 17 installed; `app/database/schema.sql` (4 tables, CHECK/UNIQUE/FK CASCADE+RESTRICT, indexes, `set_updated_at` trigger; re-runnable with DROP) and `seed.sql` (2 users, 6 categories, 18 expenses, 5 incomes) run in `expense_db`; `app/config/settings.py` (own `.env` loader, `Settings` with masked `__repr__`), `.env` + `.env.example`. Constraint errors mapped (Unique → 409, FK on delete → 409). Guide: [documentation/13-database-schema-and-config.md](documentation/13-database-schema-and-config.md)
- [x] Phase 4, Step 14: `app/database/connection.py` (`get_connection()` with `dict_row`), parameterized queries (`%s` + tuple), `app/database/sql_injection_demo.py` (unsafe f-string leaks all users vs safe `%s`; safe `ILIKE` search with `%` in the value). Run: `python -m app.database.sql_injection_demo`. Guide: [documentation/14-psycopg-and-sql-injection.md](documentation/14-psycopg-and-sql-injection.md)
- [x] Phase 4, Step 15: `connection.py` gains `open_pool()` / `close_pool()` (`ConnectionPool`, min 1 / max 5, `dict_row`) and the `@contextmanager get_transaction()` (commit on success, rollback + re-raise on any exception). `app/database/transaction_demo.py` proves commit, FK-error rollback and Python-error rollback, then cleans up. Id gaps from sequences explained. The developer said "no idea" to both questions; explained with a printed trace (A→B→block→C/D→E). Guide: [documentation/15-connection-pool-and-transactions.md](documentation/15-connection-pool-and-transactions.md)
- [x] Phase 4, Step 16: `app/database/repositories/base_repository.py` (generic CRUD with `psycopg.sql.Identifier`, `RETURNING *`, `rowcount`; `ForeignKeyViolation` → `ValidationError` 400 in create/update) + `expense_repository.py` (4 class attributes + `to_values`), `Expense.from_row`, `open_pool()`/`close_pool()` in `main.py`, one-line swap in `expense_routes.py`. All endpoints verified on PostgreSQL. Exercise completed by Claude at the developer's request; the developer said "no idea" to both questions (answers explained). Guide: [documentation/16-repository-and-the-swap.md](documentation/16-repository-and-the-swap.md)
- [x] Phase 4, Step 16b (25 Dec): `ExpenseRepository.find_page()` builds `WHERE` from fixed condition strings + a params list (`user_id`, `category_id`, month as a date range, `min_amount`), `ORDER BY expense_date DESC, id DESC LIMIT/OFFSET`, `COUNT(*)` for total; `ExpenseService.list_expenses` delegates; route uses keyword arguments. Results identical to the Python version. Exercise (`min_amount`) completed by Claude at the developer's request. Guide: [documentation/16b-filters-and-paging-in-sql.md](documentation/16b-filters-and-paging-in-sql.md)
- [x] **Phase 4 complete (25 Dec).**
- [ ] **Pending task list for the demo (25 Dec, 28 tasks, ~14.5h):** A. code: Users API (409 email), Categories API (409 name / in use), health, 2 SQL reports, CSV endpoint, category-belongs-to-user rule, (extra 2 reports, Incomes); B. tests: service unit test with a fake repo, integration test, security check; C. clean-up: remove `hello_routes.py`, empty `controllers/` + `exceptions/`, use `settings.host/port`, update plan doc response shapes, **git commit**; D. demo pack: Postman collection, README, architecture diagram, ERD, Books API script, slides, demo script, backup screenshots, DB reset, rehearsal.
- [x] Phase 5, Step 17 (25 Dec): Users API. `BaseRepository` gains `unique_messages`, the `@contextmanager _db_errors()` (FK → 400, `UniqueViolation` → 409 by constraint name) and shared `_find_page()`; `ExpenseRepository.find_page` uses it. `UserRepository` (search name/email with `ILIKE`), `UserService._clean` (trim + lowercase email), `user_routes.py` CRUD + `GET /api/users/{id}/expenses` (404 if user missing; exercise completed by Claude at the developer's request). Validator fix: `is_valid_email(email.strip())`. Guide: [documentation/17-users-api.md](documentation/17-users-api.md)
- [x] Phase 5, Step 18 (25 Dec): Categories API (`Category` model, `CategoryValidator`, `CategoryRepository` with `user_id` filter + `ORDER BY user_id, name`, `CategoryService`, `category_routes.py`). `_db_errors(deleting=False)`: FK on delete → 409 "in use". Exercise (completed by Claude at the developer's request): `ExpenseService(store, category_store)._check_category_owner` → 400 if the category belongs to another user or does not exist. Questions: Q1 wrong (answered 409; per-user UNIQUE allows it → 201), Q2 right. Guide: [documentation/18-categories-api.md](documentation/18-categories-api.md)
- [x] Phase 5, Step 19 (25 Dec): `GET /health` (`check_database(timeout=2)` in `connection.py`; 200 up / 503 down). `ReportRepository` (`category_totals` with `LEFT JOIN` + `COALESCE` + date filter in `ON`; `monthly_totals` with `EXTRACT` + `GROUP BY`; `total_amount(table, date_column, ...)` with `sql.Identifier`) and `ReportService` (added below the Step 6 functions in `report_service.py`; 12 months filled with a dict comprehension). Routes `/api/reports/category-expenses`, `/monthly-expenses`, `/balance` (exercise, completed by Claude at the developer's request). Both questions answered right. Guide: [documentation/19-health-and-sql-reports.md](documentation/19-health-and-sql-reports.md)
- [-] **CSV export endpoint: dropped (25 Dec, the developer's decision).** Not built; CSV stays as the Step 7 file export (`export_service.export_csv`). Demo plan row 16 now shows the balance report instead. Do not re-propose it.
- [-] **Phase 6 tests: skipped (25 Dec, the developer's decision, option C).** No service/integration/security tests are added; the demo runs the existing 10 unit tests (`test_money`, `test_reports`). A tested draft (fake repository + 13 service tests) exists only in the scratchpad. Do not re-propose unless asked.
- [ ] **Next: clean-up (C)**: remove `hello_routes.py` + empty `controllers/` and `exceptions/`, use `settings.host/port` in `main.py`, fix the import order in `main.py`, update the plan doc's response shapes, **git commit**. Then the demo pack (D).
- Teaching note (24 Dec): the developer often answers "no idea" to the understanding questions. Ask simpler, concrete questions (predict an output, pick from 2 options) instead of open "why" questions.
- [ ] Phase 4: PostgreSQL · Phase 5: business features · Phase 6: testing · Phase 7: demo pack
- [ ] After the POC: move `app/core/` out to its own top-level package so other POCs can reuse it. **Decided 22 Dec: option A**: rename to `minihttp/` at the project root (next to `app/`), same repo; find-and-replace `app.core.` → `minihttp.` in the app's imports; nothing inside `core/` changes (relative imports). About 30 min. Upgrade later to an installable package (`pyproject.toml` + `pip install -e`) only if a second project needs it.

Keep this Progress list updated when a step is finished.
