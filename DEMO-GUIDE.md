# Python (POC): how every file works

Dec 28, 2026

## The big picture

The project is a REST API for tracking expenses and income, written in plain Python 3.14 with PostgreSQL. It has two packages: `minihttp/`, a tiny web framework we wrote ourselves, and `app/`, the Expense API built on top of it. The only outside libraries are `psycopg` (PostgreSQL driver) and `psycopg_pool` (connection pool).

Every request travels through the same layers, one step each:

1. **`http.server`** (Python standard library) accepts the TCP connection; `ThreadingHTTPServer` gives each request its own thread.
2. **`minihttp/handler.py`** turns the raw request into a `Request` object and catches every error in one place.
3. **`minihttp/router.py`** finds the route function that matches the method and path, e.g. `GET /api/expenses/5`.
4. **`app/routes/*.py`** (the controller) reads the request and calls the service.
5. **`app/services/*.py`** applies business rules and validation; it knows nothing about HTTP or SQL.
6. **`app/database/repositories/*.py`** runs parameterized SQL through the connection pool.
7. **PostgreSQL** stores the data; the answer flows back up and `Response` sends it as JSON.

Node.js comparison: `minihttp` plays the role of Express, `Request`/`Response` are `req`/`res`, and `APIGroup` is `express.Router()`.

## Why we built it this way

Every decision below served one goal: learn core Python by building the parts a framework normally hides.

| Decision | What we did | Why |
| --- | --- | --- |
| No web framework | Built `minihttp/` on `http.server`, `json` and `urllib.parse` instead of FastAPI, Flask or Django | To understand routing, request parsing and error handling by writing them; a framework would hide exactly what we wanted to learn |
| Separate `minihttp/` package | It never imports from `app/`; port, host and body limit are passed in | It is reusable: any new Python project can build on it (we proved this with a second, unrelated Books API) |
| Layers: route → service → repository | Each layer has one job | Business rules can be tested without HTTP or a database; SQL changes don't touch routes |
| Dependency injection | Services receive their repository in `__init__` (`ExpenseService(ExpenseRepository(), CategoryRepository())`) | We swapped JSON-file storage for PostgreSQL by changing one line; tests can pass a fake store |
| `BaseRepository` | Generic find / create / update / delete for any table | A new table needs only a small subclass: table name, columns, model |
| PostgreSQL + `psycopg` 3 | Parameterized queries only (`%s` placeholders) | User input never becomes SQL text, so SQL injection is impossible |
| Connection pool | `psycopg_pool`, 1–5 connections, opened once at startup | Opening a connection per request is slow; the pool reuses them across threads |
| Transactions | `get_transaction()` context manager: commit on success, rollback on any error | A failed request never leaves half-written data |
| Money as `Decimal` | `Money` class in Python, `NUMERIC(12,2)` in SQL, sent as a string in JSON | Floats are inexact: `0.1 + 0.2` gives `0.30000000000000004`; money must be exact |
| One central error handler | Errors are exception classes with a status code; `handler.py` turns them into JSON | Routes stay short: they `raise NotFoundError(...)` instead of building error responses |
| Secrets in `.env` | Read by `app/config/settings.py`; `.env` is git-ignored | The database password is never in the code or in git |
| Only 2 dependencies | `psycopg[binary]`, `psycopg_pool` | Everything else is the standard library: fewer things to install, update or trust |

## Root files

The project root holds only what is needed to install, configure and run the app.

| File | What it does | Why it exists |
| --- | --- | --- |
| `requirements.txt` | Lists `psycopg[binary]>=3.2` and `psycopg_pool>=3.2` | `python -m pip install -r requirements.txt` installs everything (like `package.json` dependencies) |
| `.env` | Holds `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `HOST`, `PORT`, `LOG_LEVEL` | Keeps the password out of the code; never committed |
| `.env.example` | The same keys with no real values | Shows a new developer which keys to fill in (`copy .env.example .env`) |
| `.gitignore` | Ignores `.venv/`, `__pycache__/`, `.env`, `logs/`, `data/` | Keeps secrets, caches and runtime output out of git |
| `README.md` | Setup steps, run commands, folder table | First thing a new developer reads |
| `.venv/` | The virtual environment (Python + installed packages) | Isolates this project's packages, like a local `node_modules` |

`logs/` and `data/` are created by the app at runtime: `logs/app.log` by the logger, `data/` by the JSON store and CSV export.

## minihttp/ file by file

`minihttp` is our own mini web framework: 6 files, standard library only, and it never imports from `app/`.

| File | What it does | How it works |
| --- | --- | --- |
| `__init__.py` | Makes the folder a package and re-exports the public names | `from minihttp import Router, Response` works without knowing which file each lives in |
| `request.py` | `Request` class: method, path, query, headers, body, `path_params` | `urlsplit` separates path and query; `parse_qs` reads `?page=2`; `json()` parses the body and turns broken JSON into a 400; `get_int()` reads a number from the query with min/max checks; bodies over 1 MB are refused with 413 |
| `response.py` | `Response(status, body, headers)` | `send()` writes the status line, `Content-Type: application/json`, `Content-Length` and the JSON body; `default=str` turns `Decimal` and dates into strings |
| `router.py` | `APIGroup` and `Router` | `@group.get("/{id:int}")` is a decorator that only registers the function; `compile_path` turns `/api/expenses/{id:int}` into the regex `^/api/expenses/(?P<id>\d+)$`; `resolve()` returns the first match, raises 405 if the path matches but the method does not, else 404 |
| `handler.py` | `make_handler(router)` builds the class `http.server` needs | Every `do_GET` / `do_POST` / `do_PUT` / `do_PATCH` / `do_DELETE` calls `_handle()`: build the Request, resolve the route, call it. `AppError` becomes its JSON error; any other exception is logged with its traceback and the client gets a plain 500 |
| `errors.py` | `AppError` and its subclasses | Each class knows its status: `ValidationError` 400, `UnauthorizedError` 401, `NotFoundError` 404, `MethodNotAllowedError` 405 (with an `Allow` header), `ConflictError` 409, `PayloadTooLargeError` 413. The error body is always `{"error", "message", "details"}` |

Why `make_handler` uses a closure: `http.server` wants a class, not an object, so the router is captured inside a class built at startup.

## app/ file by file

`app/` is the Expense API, organised in layers. Each API (users, categories, expenses, incomes) has one file per layer: route, service, validator, model, repository.

### Start-up and configuration

| File | What it does | Why |
| --- | --- | --- |
| `app/__init__.py` | Marks `app` as a package; holds `APP_NAME` and `__version__` | Shown in the start-up log and in `/health` |
| `app/main.py` | Entry point (`python -m app.main`): sets up logging, opens the DB pool, builds the router, starts `ThreadingHTTPServer`; on Ctrl+C closes the server and the pool | One place to see how the whole app is wired; a new API = one more `router.include(...)` line |
| `app/config/settings.py` | Reads `.env` into environment variables, then builds one shared `settings` object with defaults | All config in one place; real environment variables win over `.env`; `__repr__` masks the password |

### routes/ — the controllers (HTTP in, HTTP out)

| File | What it does |
| --- | --- |
| `health_routes.py` | `GET /health`: 200 with `database: up`, or 503 `degraded` when PostgreSQL does not answer |
| `user_routes.py` | CRUD for users, `?search=` on name or email, plus `GET /api/users/{id}/expenses` |
| `category_routes.py` | CRUD for categories, filter by `?user_id=` |
| `expense_routes.py` | CRUD for expenses, filters `user_id`, `category_id`, `month=YYYY-MM`, `min_amount` |
| `income_routes.py` | CRUD for incomes, filters `user_id`, `source`, `month` |
| `report_routes.py` | 4 reports; each needs `?user_id=` (400 if missing, 404 if unknown) |
| `helpers.py` | Shared helpers: `read_paging` (page default 1, size default 20, max 100), `page_response` (the list shape), `required_user_id`, `query_date` |

Each route function is short: read the request, call the service, return a `Response`. It never writes SQL.

### services/ — business rules

| File | Rules it holds |
| --- | --- |
| `user_service.py` | Validates users, trims the name, trims and lowercases the email |
| `category_service.py` | Trims the name; a blank description becomes NULL; the owner (`user_id`) cannot change on update (400) |
| `expense_service.py` | Validates the body; the category must exist and belong to the same user (400); update checks the expense exists first (404 before 400) |
| `income_service.py` | Same pattern for incomes |
| `report_service.py` | Two versions: in-memory functions (`total`, `total_by_category`, `top_expenses`...) that show `map`, `filter`, `sorted`, generators; and `ReportService`, which asks PostgreSQL and is what the API uses |
| `export_service.py` | Writes expenses to `data/expenses.csv` with a generator (`yield`), one row at a time |

Services receive their repository in `__init__` (dependency injection) and never import HTTP or SQL code.

### validators/ — input checks

| File | What it checks |
| --- | --- |
| `rules.py` | Shared checks: `is_positive_int` (rejects `True`, which Python treats as 1), `parse_amount`, `parse_date`, `MAX_AMOUNT`, `MAX_DESCRIPTION` |
| `user_validator.py`, `category_validator.py`, `expense_validator.py`, `income_validator.py` | One per entity. They collect every bad field into one dict and raise one `ValidationError`, so the client fixes all fields in one go. Example: amount > 0, date in `YYYY-MM-DD` and not in the future |

### models/ — data classes

| File | What it is |
| --- | --- |
| `money.py` | `Money`: an exact amount as `Decimal`, rounded to 2 places (half up). Operator overloading (`__add__`, `__eq__`, `__lt__`...) makes `+`, `==`, `sorted()` work; multiplying by a float is refused on purpose |
| `user.py`, `category.py`, `expense.py`, `income.py` | Plain classes. `from_dict` builds from JSON, `from_row` builds from a database row, `to_dict` produces JSON (amount as the string `"250.50"`, date as `"2026-12-28"`) |

### database/ — PostgreSQL access

| File | What it does |
| --- | --- |
| `connection.py` | `open_pool` / `close_pool` (one shared pool, 1–5 connections); `get_transaction()` (borrow a connection, commit on success, rollback on error, always close the cursor); `check_database()` for `/health` |
| `repositories/base_repository.py` | Generic `find_all`, `find_by_id`, `create`, `update`, `delete`, `_find_page`. Turns DB errors into app errors: foreign key → 400 (or 409 on delete), unique → 409 |
| `repositories/user_repository.py` | Users table; duplicate email → 409 "Email is already in use"; `ILIKE` search |
| `repositories/category_repository.py` | Categories table; filter by owner |
| `repositories/expense_repository.py` | Expenses table; filters, newest first; the month becomes a date range so the `(user_id, expense_date)` index is used |
| `repositories/income_repository.py` | Incomes table; filters by user, source, month |
| `repositories/report_repository.py` | Read-only SQL with `GROUP BY`, `SUM`, `COUNT`, `LEFT JOIN`, `COALESCE`; PostgreSQL does the maths |
| `schema.sql` | Creates the 4 tables, foreign keys, `CHECK (amount > 0)`, indexes and an `updated_at` trigger. It drops the tables first, so it also resets the demo |
| `seed.sql` | Demo data: 2 users, 6 categories, 18 expenses, 5 incomes |
| `file_store.py` | Phase 2 JSON-file storage with the same methods as the repository. No longer used by the API; kept to show the one-line swap |

### utils/ — shared helpers

| File | What it does |
| --- | --- |
| `logger.py` | `setup_logging()`: every log line goes to the console and to `logs/app.log` |
| `decorators.py` | `@log_execution_time`: logs how many milliseconds a function took; `functools.wraps` keeps the original name |
| `dates.py` | `parse_month("2026-12")` and `month_range(year, month)` → first day and first day of the next month |

## API endpoints

The API has 26 endpoints; all bodies and replies are JSON. Lists accept `?page=` and `?size=` (default 20, max 100) and return `{data, count, page, pages, size, total}`. Errors return `{error, message, details}`.

| Resource | Endpoints | Filters / notes |
| --- | --- | --- |
| Health | `GET /health` | 200 when the DB answers, 503 when it does not |
| Users | `GET`, `POST /api/users` · `GET`, `PUT`, `DELETE /api/users/{id}` · `GET /api/users/{id}/expenses` | `?search=` in name or email; duplicate email → 409 |
| Categories | `GET`, `POST /api/categories` · `GET`, `PUT`, `DELETE /api/categories/{id}` | `?user_id=`; same name twice for one user → 409; delete while expenses use it → 409 |
| Expenses | `GET`, `POST /api/expenses` · `GET`, `PUT`, `DELETE /api/expenses/{id}` | `?user_id=`, `category_id`, `month=2026-12`, `min_amount`; newest first |
| Incomes | `GET`, `POST /api/incomes` · `GET`, `PUT`, `DELETE /api/incomes/{id}` | `?user_id=`, `source`, `month` |
| Reports | `GET /api/reports/category-expenses` · `monthly-expenses` · `monthly-income` · `balance` | All need `?user_id=`; `from` / `to` dates or `year` |

Status codes used: 200 OK, 201 Created, 204 No Content (delete), 400 bad input, 404 not found, 405 wrong method, 409 conflict, 413 body too large, 500 bug, 503 database down.

## One request end to end: POST /api/expenses

Creating an expense touches every layer once and returns `201 Created` with the saved row. Body sent: `{"user_id": 1, "category_id": 2, "amount": "250.50", "expense_date": "2026-12-20", "description": "Lunch"}`.

1. `ThreadingHTTPServer` accepts the connection and starts a thread; it calls `Handler.do_POST()`, which calls `_handle()`.
2. `Request.from_handler()` reads `Content-Length`, refuses bodies over 1 MB (413) and reads the body bytes.
3. `router.resolve()` matches `POST` + `/api/expenses` to `create_expense` in `expense_routes.py`.
4. `create_expense` calls `request.json()` (broken JSON → 400) and passes the dict to `service.create_expense(data)`.
5. `ExpenseService._validate()` runs `ExpenseValidator`: ids positive, amount > 0, date valid and not in the future. Any problem → one `ValidationError` listing every bad field.
6. `_check_category_owner()` loads category 2 and checks it belongs to user 1; otherwise 400.
7. `Expense.from_dict()` builds the model; `"250.50"` becomes `Money` (an exact `Decimal`).
8. `ExpenseRepository.create()` builds `INSERT INTO "expenses" (...) VALUES (%s, ...) RETURNING *` and runs it inside `get_transaction()`: commit on success, rollback on error.
9. PostgreSQL checks the foreign keys and `CHECK (amount > 0)`, stores the row and returns it with its new `id`.
10. `Expense.from_row()` turns the row into a model; the route returns `Response(201, expense.to_dict())`.
11. `Response.send()` writes the status, headers and JSON. If any step raised an `AppError`, `_handle()` sent that error's JSON instead; any other exception became a logged 500.

## Likely demo questions and short answers

| Question | Short answer |
| --- | --- |
| Why not FastAPI, Flask or Django? | This was a learning project. Building routing, request parsing and error handling by hand taught how frameworks work inside. For a real product we would use a framework. |
| Is `minihttp` production-ready? | No. It has no HTTPS, authentication, CORS or streaming. It is good for learning, internal tools and demos. |
| How does routing work? | Each path like `/api/expenses/{id:int}` is compiled once into a regex. For each request the router tries the routes in order; the first match wins, `{id:int}` is converted to an `int`. |
| What happens with a wrong method, e.g. `PATCH /api/expenses/1`? | The path matches but the method doesn't, so the router raises `MethodNotAllowedError`: 405 with an `Allow: GET, PUT, DELETE` header. |
| How do you handle errors? | One central place, `handler.py`. Expected errors are `AppError` subclasses with a status code; unexpected ones are logged with the traceback and the client sees only a plain 500. |
| How do you prevent SQL injection? | Values are always `%s` parameters, sent separately from the SQL text. Table and column names use `sql.Identifier`. |
| Why `Decimal` and not `float` for money? | Floats are binary approximations: `0.1 + 0.2 = 0.30000000000000004`. `Decimal` is exact; the database uses `NUMERIC(12,2)` and JSON sends the amount as a string. |
| What is the connection pool for? | Opening a PostgreSQL connection is slow. The pool keeps 1–5 open and lends them to request threads. |
| What if something fails halfway through a write? | `get_transaction()` rolls back on any exception, so nothing is half-saved. |
| Is the server multi-threaded? | Yes, `ThreadingHTTPServer` runs each request in its own thread; the pool is thread-safe. |
| How would you add a new API, e.g. Budgets? | Add a table in `schema.sql`, a model, a validator, a `BudgetRepository(BaseRepository)` with table and columns, a service, a routes file, and one `router.include(...)` line in `main.py`. |
| What is dependency injection here? | Services get their repository passed in, e.g. `ExpenseService(ExpenseRepository(), CategoryRepository())`. We swapped JSON storage for PostgreSQL by changing one line. |
| How is the password kept safe? | It lives only in `.env`, which is git-ignored. `settings.py` reads it, and `Settings.__repr__` masks it so it never appears in logs. |
| What happens when the database is down? | `GET /health` returns 503 `degraded`. Other endpoints fail with a logged 500; the server keeps running. |
| How is paging done? | In SQL: `COUNT(*)` for the total, then `LIMIT size OFFSET (page-1)*size`. Size is capped at 100 so nobody can request a million rows. |
| Can a user add an expense in another user's category? | No. The service checks that the category's owner is the same user and returns 400 otherwise. |
| What happens when you delete a category that has expenses? | The foreign key is `ON DELETE RESTRICT`; PostgreSQL refuses and the repository turns that into 409 Conflict. |
| Is there authentication? | No. It was out of scope for this project; `user_id` is passed in the request. Adding login would be the first step to production. |
| Are there tests? | Unit tests were written during the course (money and reports), but they are not part of this trimmed demo copy. |
| What Python features does it show? | Classes and operator overloading (`Money`), decorators (routing, `@log_execution_time`), context managers (`get_transaction`), generators (CSV export), closures (`make_handler`), packages and relative imports, `map` / `filter` / `sorted`. |
