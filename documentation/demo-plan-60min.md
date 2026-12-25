# 60-Minute Team Demo Plan: Expense Management POC (pure Python)

**Goal of the session:** show the team that a production-style REST API can be built with **Python's standard library only** (no Flask/FastAPI/Django), explain how frameworks work under the hood, and show the main Python Core features in real code.

**Story in one line:** *"I learned Python by building an Expense API from scratch: my own mini framework, a layered design, and PostgreSQL with safe SQL and transactions."*

---

## Agenda at a glance
| Time | Section | Type |
|---|---|---|
| 0–5 | 1. Intro: problem, goals, rules | Slides |
| 5–12 | 2. Architecture: layers and one request's journey | Slides + code |
| 12–22 | 3. The mini framework (`minihttp/`): how Express works under the hood | Code + live |
| 22–35 | 4. Live API demo in Postman | **Live** |
| 35–45 | 5. PostgreSQL: schema, SQL injection, transactions, the one-line swap | Live + code |
| 45–52 | 6. Python Core highlights (Python vs JavaScript) | Code + live |
| 52–55 | 7. Adding a new API in 7 steps | Slide |
| 55–60 | 8. Lessons learned, next steps, Q&A | Slides |

---

## 1. Intro (0–5 min)
**Show:** title slide, then a "goals and rules" slide.
**Say:**
- Why: learn Python Core by building something real, not by tutorials.
- What: an Expense & Finance API (users, categories, expenses, incomes, reports).
- The rules I set myself:
  - **No web framework.** Python's built-in `http.server`, `json`, `urllib.parse` only.
  - **Only 2 external packages:** `psycopg` and `psycopg_pool` (the PostgreSQL driver).
  - Money is never a `float`: `Decimal` in Python, `NUMERIC(12,2)` in SQL.
- What you'll see today: the architecture, a live API, the database layer, and the Python features I used.

## 2. Architecture (5–12 min)
**Show:** layer diagram ([diagrams/architecture.svg](diagrams/architecture.svg); Mermaid version and the request sequence in [architecture.md](architecture.md)), then the folder structure in VS Code.
```
Postman → http.server → minihttp/handler → Router → routes (controller)
        → Service (business rules) → Repository (SQL) → PostgreSQL
```
**Walk through one request:** `POST /api/expenses`
1. `Request.from_handler` reads the bytes (rejects bodies over 1 MB with **413**).
2. `Router.resolve` matches the path and method (**404** / **405** otherwise).
3. The route function calls `ExpenseService.create_expense`.
4. `ExpenseValidator` collects **all** field errors at once (**400** with `details`).
5. The repository runs a parameterized `INSERT ... RETURNING` inside a transaction.
6. `Response` turns the result into JSON (Decimal/date-safe, ₹ preserved) → **201**.

**Say:** each layer has one job. The service knows nothing about HTTP or the database, and that is what makes the database swap in section 5 a one-line change.

## 3. The mini framework, `minihttp/` (12–22 min)
**Show code (keep each file on screen for about 1 minute):**
| File | Point to make |
|---|---|
| `router.py` → `compile_path` | `"/api/expenses/{id:int}"` becomes the regex `^/api/expenses/(?P<id>\d+)$`. This is what Express does with `/:id`. |
| `router.py` → `APIGroup.route` | `@group.get("/{id:int}")` is a decorator with arguments. It **registers** the function at import time; it doesn't wrap it. |
| `router.py` → `resolve` | First match wins; wrong method → **405 + `Allow` header** (Express doesn't do this by default). |
| `handler.py` → `_handle` | One central error handler: `AppError` → clean 4xx JSON; any other exception → full traceback in the log, generic **500** to the client (no stack traces leak). |
| `request.py` → `get_int` | Query params are validated: `?page=abc` → 400, not a silent `NaN` as with `parseInt`. |

**Live (1 minute):** run the small **Books API** ([examples/books_api.py](../examples/books_api.py)) built on the same `minihttp/` package with zero changes. This proves it is a reusable library.
```cmd
python -m examples.books_api
```
It starts a server, sends 8 requests and prints one line each: 200 list, 201 create, 200 update, **404**, **400** with `details`, **400** broken JSON, **405** with the allowed methods, 204 delete. Point at the file: one import line `from minihttp import ...`, five route functions, no `app/` imports, no database. (`--serve` keeps it running on port 8001 for Postman.)
**Say:** "`minihttp/` never imports from the app. It started as `app/core/` and was moved out to its own top-level package once the POC was done; the app only changed its import lines."

## 4. Live API demo in Postman (22–35 min)
Run the Postman collection [`postman/Expense-POC.postman_collection.json`](../postman/README.md), folder **1. Demo flow**, **in this order** (the DB is reset with `schema.sql` + `seed.sql` before the demo). Each request has a test, so the **Test Results** tab shows green checks. The **Cleanup** folder at the end removes the demo data.
| # | Request | Shows |
|---|---|---|
| 1 | `GET /health` | Server and DB are up (503 if the DB is down) |
| 2 | `POST /api/users` | 201 |
| 3 | `POST /api/users` with the same email | **409 Conflict** |
| 4 | `POST /api/categories` | 201 |
| 5 | `POST /api/expenses` (₹ amount, Unicode description) | 201, `"amount": "250.50"` as an exact decimal |
| 6 | `POST /api/expenses` with bad data (negative amount, future date, `user_id: true`) | **400** with a `details` entry for every bad field |
| 7 | `POST` with broken JSON `{"amount": }` | 400 "Request body is not valid JSON". The server doesn't crash. |
| 8 | `GET /api/expenses?user_id=1&month=2026-12&page=1&size=5` | Filters + pagination (`page`, `pages`, `total`) |
| 9 | `GET /api/expenses?size=500` | 400: a size cap protects the server |
| 10 | `PUT /api/expenses/{id}` | 200; the id comes from the URL, never from the body |
| 11 | `PATCH /api/expenses/{id}` | **405** with `Allow: GET, PUT, DELETE` |
| 12 | `DELETE /api/expenses/{id}` twice | 204, then 404 |
| 13 | `DELETE /api/categories/{id}` that has expenses | **409**: the category is in use |
| 14 | `GET /api/reports/monthly-expenses?user_id=1&year=2026` | 12-month totals from SQL `GROUP BY` |
| 15 | `GET /api/reports/category-expenses?user_id=1` | Totals per category |
| 16 | `POST /api/incomes` (e.g. a 5000.50 bonus) | 201; the newest API, built from the same pieces in a few small files |
| 17 | `GET /api/reports/balance?user_id=1&from=2026-12-01&to=2026-12-31` | Income − expense = balance, exact `Decimal` maths (includes the new income) |

**Also show:** `logs/app.log` with the request lines and timing.

## 5. PostgreSQL (35–45 min)
**Show:**
1. **ERD** ([diagrams/erd.svg](diagrams/erd.svg); details in [erd.md](erd.md)) (users → categories → expenses, users → incomes). Explain:
   - `NUMERIC(12,2)` for money,
   - the `ON DELETE RESTRICT` foreign key (why #13 returned 409),
   - indexes matched to the main query.
2. **SQL injection demo (the highlight):**
   - Wrong way: an f-string builds the SQL. The input `' OR '1'='1` returns **every** row.
   - Right way: `cur.execute("... WHERE email = %s", (email,))`. The same input returns nothing.
3. **Transaction rollback:** `with get_transaction() as cur:` with an error forced halfway through. pgAdmin shows that nothing was saved. Like a `try/commit/catch/rollback` block, but automatic.
4. **The one-line swap:** `ExpenseService(FileExpenseStore())` became `ExpenseService(ExpenseRepository())` (later also given a `CategoryRepository()` for the owner rule). Routes, service, models and validators did not change. This is dependency injection paying off.

## 6. Python Core highlights (45–52 min)
Short code snippets, each compared with JavaScript:
| Feature | Where | Demo line |
|---|---|---|
| Operator overloading | `Money` | `0.1 + 0.2` in JS = `0.30000000000000004`; `Money("0.10") + Money("0.20")` = `0.30` |
| Decorators | `@log_execution_time` | One line above a function → timing in the log |
| Generators | `export_service.expense_rows()` (Step 7, CSV to a file) | `yield` produces rows one by one: low memory for large exports |
| Context managers | `with get_transaction()`, `with open()` | Commit/rollback and cleanup are guaranteed |
| Comprehensions | filters, `to_dict` lists | `[e for e in expenses if e.user_id == 2]` vs `.filter(...)` |
| Custom exceptions | `AppError` → 400/404/405/409/413 | One hierarchy maps directly to HTTP status codes |
| Unit tests | `python -m unittest discover` | Run live: all tests pass |

## 7. Adding a new API in 7 steps (52–55 min)
1. SQL table → 2. model → 3. validator → 4. repository (`class XRepository(BaseRepository)`) → 5. service → 6. routes file (`APIGroup`) → 7. one `router.include(...)` line.
**Say:** "The routing, parsing, error handling and logging code is never touched again. That's what a framework gives you, and now we know how it works inside."

## 8. Lessons learned and Q&A (55–60 min)
**Python vs Node.js takeaways:**
- `Decimal` for money; JS has no built-in decimal type.
- Indentation is syntax, and type errors show up at runtime: tests matter.
- Batteries included: HTTP server, JSON, CSV, logging, unittest, all in the standard library.
- Decorators and context managers make cross-cutting code (timing, transactions) very clean.

**Mistakes that taught me the most:** tuple keys (`params["a","b"]`), `except` order, bytes vs str in `Content-Length`, mutable default arguments.
**Next steps:** make `minihttp` pip-installable (`pyproject.toml`) for other projects, middleware (CORS, auth), a small React UI, Docker.
**Q&A.**

---

## Preparation checklist (Thu 24)
- [ ] `seed.sql` resets the DB to a known state; run it 5 minutes before the demo
- [x] Postman collection in the order of section 4, saved in `postman/`
- [x] Slides (14): cover, agenda, goals and rules, architecture, request flow, minihttp, live (Postman), ERD, SQL injection, transactions + swap, Python vs JS, 7 steps, lessons, Q&A. Speaker notes on every slide. Deck: https://claude.ai/artifact/Rz7nmmDATpBJ23MxWo4jnX (export to PowerPoint or PDF from Share › Export). Fill in the presenter name and date on the cover.
- [x] Books API script ready for section 3 (`python -m examples.books_api`)
- [x] SQL injection demo script ready for section 5 (`python -m app.database.sql_injection_demo`)
- [x] Remove `hello_routes.py` and the empty `controllers/` and `exceptions/` folders
- [ ] VS Code: font size up, files to show opened in tabs in demo order
- [ ] **Backup:** screenshots of every Postman response, in case the live demo fails
- [ ] One full timed rehearsal

## If something isn't finished by Thursday
| Missing | Change in the demo |
|---|---|
| Incomes API | Skip; show the expenses flow only (the agenda doesn't depend on it) |
| Reports #14/#15 | Show the in-memory `report_service` + unit tests instead |
| PostgreSQL | Section 5 becomes slides: ERD + the injection demo as code; present the swap as the next step |
