# Expense & Finance Management System — Phase 1 Planning

## Context
You want to learn Python Core by building a real backend POC: an Expense & Finance Management System. It uses plain Python only (no framework, just `http.server`) plus PostgreSQL through `psycopg`. You will demo it to your team at the end.
**Scope decision:** no FastAPI (and no other framework). The whole API stays hand-built with Python's built-in modules.
The project lives at `D:\Jigar Patel\Demo\Python\expense-management-poc` and runs on **Python 3.14**. Earlier Python practice files are in the separate folder `D:\Jigar Patel\Demo\Python\Prectise`.
Approved on 2026-12-14. This is the master plan for the POC.

---

## 1. My Understanding of the Project
- **Goal:** learning first, product second. Every feature exists to teach one or more Python topics.
- **Users:** one API consumer (Postman). There is no frontend. Auth is out of scope at first (optional later: an API key header).
- **Data:** each user owns categories, expenses, and incomes. Reports are computed from expenses and incomes.
- **Build style:** one small piece at a time. Each step ends with something you can run, plus an exercise for you.
- **Constraint:** Python only. Node.js appears only in comparison tables and short snippets in the explanations.

## 2. Recommended Architecture
```
Postman ──HTTP──▶ main.py (http.server.ThreadingHTTPServer)
                     │
                     ▼
              RequestHandler (do_GET/do_POST/do_PUT/do_DELETE)
                     │  parses path, query, headers, JSON body → Request object
                     ▼
              Router  (regex route table: method + path pattern → controller fn)
                     │
                     ▼
              Controller  (reads Request, calls validator + service, builds Response)
                     │
                     ▼
              Validator   (checks input, raises ValidationError)
              Service     (business rules, e.g. "category must belong to user")
                     │
                     ▼
              Repository  (SQL only, parameterized queries)
                     │
                     ▼
              Database layer (psycopg ConnectionPool, transaction context manager)
                     │
                     ▼
                PostgreSQL
```
**What each layer does (Express comparison):**
| Layer | Job | Express equivalent |
|---|---|---|
| main.py | Entry point: loads config, sets up logging, registers routes, opens the port | `index.js` / `app.listen()` |
| RequestHandler | Turns raw HTTP into a Python `Request` object | Express's built-in req parsing / `body-parser` |
| Router | Finds which function handles `GET /api/expenses/5` | `app.get('/api/expenses/:id', ...)` |
| Controller | HTTP-level work: status codes, response shape | route handler `(req, res) => {}` |
| Validator | Rejects bad input early | `joi` / `express-validator` |
| Service | Business rules, independent of HTTP | service layer |
| Repository | All the SQL lives here | `pg` query module / DAO |
| Database | Connection pool and transactions | `new Pool()` from `pg` |
| Error middleware | One place that turns exceptions into JSON errors | `app.use((err, req, res, next) => ...)` |

**How data moves (Create Expense):** Postman sends `POST /api/expenses` → the handler reads `Content-Length` and the body bytes → `json.loads` → the router matches the route → the controller calls `validate_expense(data)` → the service checks that the category belongs to the user → the repository runs `INSERT ... RETURNING *` inside a transaction → the row becomes an `Expense` model → `to_dict()` → `json.dumps` → `201 Created` plus a `Content-Type: application/json` header.

### 2a. Reusable Base Routing (build once, reuse for every API)
Yes. `app/core/` is generic and has no knowledge of users or expenses, so any future API (budgets, accounts, a different project entirely) plugs in without changing it.
**What `core/` provides:**
| Piece | What it does | Reused how |
|---|---|---|
| `Router` | Stores `(method, regex, handler)`; `"/api/expenses/{id:int}"` is converted to a regex with named groups | Every module registers routes on it |
| `@router.get/post/put/delete(path)` decorators | Register a function as a route | Same as `app.get()` in Express |
| `APIGroup(prefix="/api/expenses")` | Groups routes under a common prefix | Like `express.Router()` + `app.use('/api/expenses', router)` |
| `Request` | `method`, `path`, `path_params`, `query` (typed helpers like `get_int("page", 1)`), `headers`, `json()` | Every controller gets the same object |
| `Response` / `json_response(data, status)` | Builds the status, headers, and JSON body (with a Decimal/date encoder) | All responses look the same |
| Error handling | Catches `AppError` subclasses → JSON error with the right status; unknown error → 500 and a log entry | No try/except in every controller |
| 404 / 405 handling | Unknown path → 404; known path but wrong method → 405 with an `Allow` header | Automatic |
| Middleware chain (simple) | Functions run before/after each request: request logging, timing, CORS headers, body-size limit | Like `app.use(fn)` |
| `BaseRepository` | Generic `find_by_id`, `find_all(filters, page)`, `create`, `update`, `delete`, driven by `table` + `allowed_columns` | A new table needs just a small subclass |
| `BaseCRUDService` / `BaseCRUDController` | Standard CRUD flow (validate → service → repo → response) | A simple new resource is a few lines; custom logic overrides methods |

**Adding a new API later (e.g. `budgets`):**
1. Create the `budgets` table in SQL.
2. `models/budget.py`: a `Budget` class with `from_row` / `to_dict`.
3. `validators/budget_validator.py`: the rules.
4. `repositories/budget_repository.py`: `class BudgetRepository(BaseRepository): table = "budgets"`.
5. `services/budget_service.py` (inherit `BaseCRUDService`, override only what's special).
6. `routes/budget_routes.py`: `group = APIGroup("/api/budgets")` plus the decorated handlers.
7. Add one line to the route list in `routes/__init__.py`.

The routing, parsing, error handling, and logging code is never touched again. This is also what frameworks do internally, so it's a strong demo point ("this is how Express/Spring routing works under the hood").
Build order: the generic `core/` is built in Phase 3 (steps 8–10), proven first with Users, then reused for Categories, Expenses, Incomes, and Reports.

## 3. Complete Feature Breakdown
| Module | Features |
|---|---|
| **A. Users** | Create, list (paginated, search by name/email), get by id, update (partial), delete; email format + uniqueness, name length |
| **B. Expenses** | Create, list (filter by user, category, date range, min/max amount, text search on description; paginate; sort), get by id, update, delete; must reference valid category |
| **C. Categories** | Create, list, update, delete; unique name per user; block delete if expenses exist (or reassign) |
| **D. Incomes** | Add, list history (date filter, paginate), update, delete; source + amount + date |
| **E. Reports** | Monthly expenses (year → 12 months), monthly income, total balance (income − expense, optionally in a date range), category-wise expense totals, date-range filtering on every report |
| **F. Cross-cutting** | Pagination (`page`, `limit`, returns `total`, `pages`), search/filter, logging (console + rotating file), central exception handling, input validation, CSV export of expenses (file handling), health check |

## 4. Python Core Topic → Feature Mapping
| Topic | Where it is used | Why |
|---|---|---|
| Variables, types, operators | Amount math, balance = income − expense | Basic building blocks |
| Conditions, loops | Validation checks, building the monthly report rows | Control flow |
| Strings, f-strings | Log messages, building SQL `WHERE` clauses safely (placeholders only) | Formatting |
| list / tuple / set / dict | Route table (list of tuples), allowed sort fields (set), JSON bodies (dict), query params | Picking the right data structure |
| Default / keyword args | `paginate(page=1, limit=10)` | Optional parameters with sensible defaults |
| `*args`, `**kwargs` | `log_call` decorator, `repo.update(id, **fields)` | Variable number of inputs |
| Lambda, higher-order fn | `sorted(expenses, key=lambda e: e.amount)` | Sorting data in memory |
| map / filter / reduce | Report service: total with `reduce`, category filter, amount mapping | Functional style |
| Comprehensions | `{k: v for k, v in data.items() if k in ALLOWED}`, converting rows to models | Short, readable data shaping |
| Classes, `__init__`, instance methods | `Expense`, `User`, `ExpenseService` | Modeling data and behavior |
| `@classmethod` | `Expense.from_row(row)`, `Expense.from_dict(d)` | Alternative constructors |
| `@staticmethod` | `Validator.is_valid_email(s)` | Utility function grouped under a class |
| Inheritance | `BaseRepository` → `ExpenseRepository`; `AppError` → `NotFoundError` | Reusing code |
| Encapsulation | `_pool`, `@property` for `Money.amount` | Hiding internals |
| Polymorphism | Every repository implements `find_by_id`; every `AppError` has a `status_code` | One interface, many types |
| Operator overloading | `Money.__add__`, `__sub__`, `__lt__` (uses `Decimal`) | Totals read naturally: `total = a + b` |
| Special methods | `__repr__`, `__str__`, `__eq__`, `__iter__`, `__len__` on models and on `Page` | Pythonic objects |
| Decorators | `@route("GET", "/api/expenses")`, `@log_execution_time`, `@handle_errors` | Registering routes, adding behavior without editing the function |
| Iterators | `Page` object that can be iterated | Understanding the iterator protocol |
| Generators | `stream_expenses_csv()` yields rows; `cursor` batch fetching | Large data, low memory use |
| Context managers | `with get_transaction() as cur:`, `with open(...)`, a custom `Timer` | Guaranteed cleanup / commit / rollback |
| Exceptions / custom | `AppError`, `ValidationError(400)`, `NotFoundError(404)`, `ConflictError(409)` | Clear errors mapped to status codes |
| File handling, CSV, JSON | Phase 2 JSON file storage; CSV export; `.env` reading | Persistence before the DB exists |
| Modules / packages | `app/` package layout with `__init__.py` | Organizing the code |
| Regex | Email validation, route patterns `^/api/expenses/(?P<id>\d+)$` | Pattern matching |
| datetime | Date parsing (`date.fromisoformat`), month ranges, timestamps | Reports and filtering |
| logging | `logging.config.dictConfig`, `RotatingFileHandler` in `logs/` | Production-style logs |
| Environment / config | `os.environ` plus a small `.env` loader (`python-dotenv` optional) | Keeping secrets out of the code |

## 5. Database Schema Proposal (PostgreSQL)
```sql
CREATE TABLE users (
  id          BIGSERIAL PRIMARY KEY,
  name        VARCHAR(100) NOT NULL,
  email       VARCHAR(255) NOT NULL UNIQUE,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE categories (
  id          BIGSERIAL PRIMARY KEY,
  user_id     BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  name        VARCHAR(50) NOT NULL,
  description VARCHAR(255),
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
  CONSTRAINT uq_category_user_name UNIQUE (user_id, name)
);

CREATE TABLE expenses (
  id           BIGSERIAL PRIMARY KEY,
  user_id      BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  category_id  BIGINT NOT NULL REFERENCES categories(id) ON DELETE RESTRICT,
  amount       NUMERIC(12,2) NOT NULL CHECK (amount > 0),
  description  VARCHAR(255),
  expense_date DATE NOT NULL,
  created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_expenses_user_date ON expenses(user_id, expense_date);
CREATE INDEX idx_expenses_category  ON expenses(category_id);

CREATE TABLE incomes (
  id           BIGSERIAL PRIMARY KEY,
  user_id      BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  source       VARCHAR(100) NOT NULL,
  amount       NUMERIC(12,2) NOT NULL CHECK (amount > 0),
  description  VARCHAR(255),
  income_date  DATE NOT NULL,
  created_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_incomes_user_date ON incomes(user_id, income_date);

-- shared trigger keeps updated_at current
CREATE FUNCTION set_updated_at() RETURNS trigger AS $$
BEGIN NEW.updated_at = now(); RETURN NEW; END; $$ LANGUAGE plpgsql;
-- CREATE TRIGGER ... BEFORE UPDATE ON each table
```
**Relationships:** users 1—N categories, users 1—N expenses, users 1—N incomes, categories 1—N expenses.
**Design choices:**
- `NUMERIC` + Python `Decimal` for money, never `float`.
- `RESTRICT` on the category foreign key, so expenses cannot be orphaned.
- Composite indexes match the most common query: one user's expenses in a date range.

## 6. API Endpoint List (as built, 25 Dec)
Every path except `/health` starts with `/api`. Any route can also return 400 for bad query parameters, 405 (with an `Allow` header) for a wrong method, 413 for a body over 1 MB, and 500 for an unexpected error (logged).

| Method | Path | Purpose | Codes |
|---|---|---|---|
| GET | /health | Server and DB status | 200, 503 (DB down) |
| GET | /api/users?search&page&size | List users (search in name or email) | 200 |
| GET | /api/users/{id} | Get user | 200, 404 |
| GET | /api/users/{id}/expenses?page&size | One user's expenses | 200, 404 |
| POST | /api/users | Create user (name trimmed, email lowercased) | 201, 400, 409 |
| PUT | /api/users/{id} | Update user | 200, 400, 404, 409 |
| DELETE | /api/users/{id} | Delete user (cascades to their data) | 204, 404 |
| GET | /api/categories?user_id&page&size | List categories | 200 |
| GET | /api/categories/{id} | Get | 200, 404 |
| POST | /api/categories | Create (name unique per user) | 201, 400, 409 |
| PUT | /api/categories/{id} | Update | 200, 400, 404, 409 |
| DELETE | /api/categories/{id} | Delete | 204, 404, 409 (in use) |
| GET | /api/expenses?user_id&category_id&month&min_amount&page&size | List / filter (newest first) | 200, 400 |
| GET | /api/expenses/{id} | Get | 200, 404 |
| POST | /api/expenses | Create (category must belong to the user) | 201, 400 |
| PUT | /api/expenses/{id} | Update | 200, 400, 404 |
| DELETE | /api/expenses/{id} | Delete | 204, 404 |
| GET | /api/incomes?user_id&source&month&page&size | List / filter (newest first) | 200, 400 |
| GET | /api/incomes/{id} | Get | 200, 404 |
| POST | /api/incomes | Create | 201, 400 |
| PUT | /api/incomes/{id} | Update | 200, 400, 404 |
| DELETE | /api/incomes/{id} | Delete | 204, 404 |
| GET | /api/reports/category-expenses?user_id&from&to | Totals by category | 200, 400, 404 |
| GET | /api/reports/monthly-expenses?user_id&year | 12-month totals | 200, 400, 404 |
| GET | /api/reports/monthly-income?user_id&year | 12-month totals | 200, 400, 404 |
| GET | /api/reports/balance?user_id&from&to | Income, expense, balance | 200, 400, 404 |

**Not built:** the CSV download endpoint (dropped 25 Dec; CSV stays as the Step 7 file export), and the `search`/`sort`/`max_amount`/date-range filters on expenses (replaced by `month` and `min_amount`).

**Response shapes:**
- One item: the object itself, e.g. `{"id": 1, "name": "Ravi", "email": "ravi@example.com"}`. DELETE returns 204 with no body.
- A list: `{"data": [...], "count": 5, "page": 1, "pages": 4, "size": 5, "total": 18}`.
- An error: `{"error": "validation_error", "message": "Invalid expense data", "details": {"amount": "must be greater than 0"}}`. The codes are `validation_error`, `not_found`, `conflict`, `method_not_allowed`, `payload_too_large` and `internal_error`.
- Money is a string with 2 decimals (`"250.50"`), and dates are `YYYY-MM-DD`.

## 7. Folder Structure (as built, 25 Dec)
```
expense-management-poc/
├── minihttp/                    # the reusable mini framework (moved out of app/core/ on 25 Dec)
│   ├── __init__.py              # re-exports: from minihttp import Router, Response, ...
│   ├── errors.py                # AppError → 400 / 401 / 404 / 405 / 409 / 413
│   ├── request.py               # Request (path, query, headers, json(), get_int())
│   ├── response.py              # Response (JSON body, status, headers)
│   ├── router.py                # compile_path, APIGroup (@group.get), Router (404 / 405)
│   └── handler.py               # make_handler(router): http.server glue + central error handler
├── app/
│   ├── __init__.py              # APP_NAME, __version__
│   ├── main.py                  # entry point: python -m app.main
│   ├── config/settings.py       # .env + env vars → Settings object
│   ├── routes/                  # one file per API (the route functions are the controllers) + helpers.py
│   ├── services/                # business rules per API, report_service, export_service (CSV file)
│   ├── models/                  # User, Category, Expense, Income, Money
│   ├── database/
│   │   ├── connection.py        # ConnectionPool + get_transaction() + check_database()
│   │   ├── repositories/        # BaseRepository + one per table + ReportRepository
│   │   ├── file_store.py        # Phase 2 JSON storage (kept for the "one-line swap" story)
│   │   ├── schema.sql / seed.sql
│   │   └── sql_injection_demo.py / transaction_demo.py
│   ├── utils/                   # logger.py, decorators.py, dates.py
│   └── validators/              # one validator per API + rules.py (shared checks)
├── tests/  unit/ integration/   # unittest (built-in)
├── logs/                        # git-ignored log files
├── data/                        # Phase 2 JSON storage, CSV exports
├── documentation/               # architecture, ERD, API docs, topic map, demo script
├── .env.example                 # DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD, LOG_LEVEL, PORT
├── .gitignore
├── requirements.txt             # psycopg[binary], psycopg_pool (only external deps)
└── README.md
```
**Clean-up (25 Dec):** `controllers/` and `exceptions/` were removed, because they stayed empty. The route functions in `routes/` act as the controllers, and the `AppError` hierarchy lives in `minihttp/errors.py` so that the framework stays separable.
**`minihttp/` (25 Dec):** `app/core/` was moved to the project root as `minihttp/` (decision of 22 Dec, option A). Nothing inside it changed except comments; the app's imports changed from `app.core.` to `minihttp.`.
Small additions to your suggested structure: `core/` (the "mini framework" we build: request parsing, routing, responses), plus `data/` for JSON storage (Phase 3) and CSV exports. Before creating each folder, I will explain what it is for.
**Scope decision: no `cli/`.** Phase 2 topics are built directly as the `app/` layers and checked with unit tests.

## 8. Implementation Roadmap (each step = one lesson + exercise + checkpoint)
**Phase 2 — Python Core building blocks (no CLI, no DB, no HTTP; each piece checked with unit tests)**
1. Project skeleton, venv, packages/modules, `__init__.py`
2. Models with classes, `__init__`, `__repr__`, `@classmethod from_dict`, `Money` with operator overloading
3. Custom exceptions and validators (regex, datetime)
4. JSON file storage with context managers (`with open`) → `FileExpenseStore`
5. Logging setup and decorators (`@log_execution_time`)
6. Report calculations (loops, conditions, map/filter/reduce, comprehensions, lambdas) + unit tests
7. Generators (CSV export) and an iterator (`Page`)
*Checkpoint quiz before Phase 3.*

**Phase 3 — Python API (http.server, still file storage)**
8. Hello-world `http.server`: understand the request line, headers, and body
9. `Request`/`Response` classes, JSON parsing, status codes
10. Generic, reusable Router (regex, path params, `APIGroup`, decorators, 404/405, middleware, central error handler) — see 2a
11. Users + Categories CRUD over HTTP, central error handler
12. Query params (`urllib.parse`), pagination, filtering

**Phase 4 — PostgreSQL**
13. Install PostgreSQL + pgAdmin, run `schema.sql`, seed data
14. `psycopg` connection, parameterized queries, the SQL injection demo (wrong way vs right way)
15. `ConnectionPool` + `get_transaction()` context manager (commit/rollback)
16. Generic `BaseRepository` + per-table subclasses replace the file store; services stay unchanged (this shows why the layers matter)

**Phase 5 — Business features:** Expenses, Incomes, Reports (SQL `GROUP BY`, `date_trunc`), search/sort, CSV export
**Phase 6 — Quality:** `unittest` for validators/models/services (fake repo), integration tests against a test DB, security review (input limits, body size cap, no stack traces in responses)
**Phase 7 — Demo pack:** architecture diagram, ERD, Postman collection, topic map, demo script, slides

## 9. Potential Technical Challenges
| Challenge | Mitigation |
|---|---|
| `http.server` is single-threaded by default | Use `ThreadingHTTPServer`; explain threads vs the Node event loop |
| No automatic body parsing | Read `Content-Length` manually; handle empty/invalid JSON → 400; cap body size |
| Money precision | `Decimal` + `NUMERIC`; custom JSON encoder for `Decimal`/`date` |
| JSON can't serialize `Decimal`/`datetime` | `json.dumps(..., default=custom_encoder)` |
| Dynamic filters without SQL injection | Build the `WHERE` from a whitelist plus `%s` placeholders; whitelist sort columns |
| Connection leaks | Pool + context manager; always return the connection |
| Partial updates (PUT with some fields) | Whitelist the fields with a dict comprehension, build `SET` from allowed keys only |
| Windows setup (psycopg, PostgreSQL service, venv activation in PowerShell) | `psycopg[binary]`, step-by-step setup notes |
| Python 3.14 is very new | Confirm `psycopg`/`psycopg_pool` wheels install; fall back to 3.12/3.13 venv if needed |
| Scope creep | Strict phase checkpoints; Users + Categories first, then the rest |

---

## 30-Minute Team Demo Plan
The POC covers far more than fits in 30 minutes, so the demo shows only the highlights. Everything else stays in `documentation/` for anyone who wants to read further.
| Time | Section | What you show |
|---|---|---|
| 0–3 min | Intro | Problem, goals, stack (pure Python + PostgreSQL, no framework) |
| 3–8 min | Architecture | Layer diagram; follow one request (`POST /api/expenses`) from Postman to the DB and back |
| 8–13 min | Mini framework (`app/core/`) | Router + `@route` decorator, `Request`/`Response`, central error handler: "how Express works under the hood" |
| 13–20 min | Live Postman demo | Create user → category → expenses → income; list with filter + pagination; the 4 reports; error cases 400 / 404 / 409 |
| 20–24 min | PostgreSQL | ERD; SQL injection demo (unsafe vs parameterized); transaction rollback |
| 24–27 min | Python Core highlights | Decorator, context manager, generator (CSV export), `Money` operator overloading; "add a new API in 7 steps" |
| 27–30 min | Wrap-up | Lessons learned, Python vs Node.js takeaways, Q&A |

**Demo prep (built in Phase 7):**
- `seed.sql` that resets the DB to a known state
- A ready Postman collection that runs in demo order
- A demo script with the exact clicks and talking points
- 8–10 slides
- Backup screenshots in case the live demo fails
- One timed rehearsal

## Verification (how each phase will be checked)
- Phase 2: `python -m unittest discover tests` checks models, validators, JSON store, reports; check the log file.
- Phase 3+: run `python -m app.main`; call every endpoint from a Postman collection (stored in `documentation/`); confirm status codes and error shapes.
- Phase 4+: check rows in pgAdmin; force an error mid-transaction and confirm the rollback.
- Phase 6: `python -m unittest discover tests` passes.
## Teaching Format for Every Step
1. Concept explained simply, with a Node.js comparison
2. Small code piece with a line-by-line explanation and what happens internally
3. You run it
4. An exercise for you to solve
5. A short understanding check before moving on
