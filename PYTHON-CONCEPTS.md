# What I learned: Python concepts used in the Expense Manager POC

For each concept: what it is, how it compares to JavaScript / Node.js, where this project uses it, and why.
At the end: why I used core Python instead of a framework (pros and cons) and short answers for questions.

## Quick summary

| Concept | One line | Where in the project |
| --- | --- | --- |
| Classes | Blueprint for objects with data + methods | `app/models/`, `app/services/`, repositories |
| Decorators | A function that wraps or registers another function | `@group.get(...)`, `@contextmanager`, `@log_execution_time` |
| Context managers | `with` block: setup before, cleanup after, always | `get_transaction()`, `open(...)` |
| Generators | Functions that `yield` values one at a time | `get_transaction()`, CSV export, report helpers |
| `Decimal` | Exact decimal numbers for money | `Money` class, validators, `NUMERIC(12,2)` |
| Packages and modules | Files and folders that you import | `app/`, `minihttp/`, `__init__.py` |
| Parameterized SQL | Values sent separately from the SQL text | Every repository (`%s` placeholders) |
| Connection pooling | Reuse open DB connections | `open_pool()` in `connection.py` |
| How a web framework works | Server → router → handler → response | `minihttp/` |

---

## 1. Classes

**What it is:** a class is a blueprint. An object made from it keeps its own data (attributes) and has
functions that act on it (methods). `__init__` is the constructor; `self` is the object itself (like `this` in JS).

**JS comparison:** same idea as `class Expense { constructor(...) {...} }`. Python adds:
- `@classmethod`: a method on the class, often used as another constructor (like a `static` factory in JS).
- `@staticmethod`: a plain function kept inside the class (like `static` in JS).
- `@property`: read a method like an attribute (like a JS `get` accessor).
- Magic ("dunder") methods: `__add__`, `__eq__`, `__repr__` make `+`, `==` and printing work on your objects.
- Inheritance: `class ExpenseRepository(BaseRepository)` (like `extends`).

**In this project:**

```python
# app/models/expense.py: a model with two "constructors"
class Expense:
    def __init__(self, user_id, category_id, amount, expense_date, description=None, id=None):
        self.user_id = user_id
        ...
    @classmethod
    def from_dict(cls, data):    # from request JSON
    @classmethod
    def from_row(cls, row):      # from a database row
```

```python
# app/models/money.py: operator overloading
def __add__(self, other):        # makes Money("10.00") + Money("5.50") work
    return Money(self._amount + other._amount)
```

```python
# app/database/repositories/expense_repository.py: inheritance
class ExpenseRepository(BaseRepository):
    table = "expenses"           # the subclass only describes its table;
                                 # find_by_id, create, update, delete come from BaseRepository
```

Also: services (`ExpenseService`) and error types (`class NotFoundError(AppError)` in `minihttp/errors.py`).

**Why:** each class has one job (model, service, repository). Inheritance removed repeated CRUD code: 4
repositories share one `BaseRepository`. Error classes carry their own status code (404, 409...), so the
handler can turn any of them into JSON in one place.

---

## 2. Decorators

**What it is:** a decorator is a function that takes a function and returns a function. The `@name` line
above a `def` is short for `func = name(func)`. Decorators can **wrap** a function (add behaviour before and
after) or just **register** it somewhere.

**JS comparison:** like Express middleware or a higher-order function: `const timed = fn => (...args) => {...}`.
Registering is like `router.get("/path", handler)`, but written above the function.

**In this project, three kinds:**

```python
# 1. Registering: minihttp/router.py (decorator factory). Used in every route file.
@group.get("/{id:int}")
def get_expense(request):
    ...
# group.get(...) returns a decorator that adds (method, path, func) to the group's route list.
```

```python
# 2. Wrapping: app/utils/decorators.py (logs how long a function takes)
def log_execution_time(func):
    @functools.wraps(func)                  # keep the original name and docstring
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            logger.info("%s took %.2f ms", func.__qualname__, ...)
    return wrapper
```

Used on `FileExpenseStore.create` / `delete` in `app/database/file_store.py` (the old JSON storage).

```python
# 3. Built-in decorators: @classmethod, @staticmethod, @property, @contextmanager
```

**Why:** routes are declared right above their function, like Flask or FastAPI, so it is easy to read which URL
runs which code. Timing or logging can be added to any function without changing its body.

---

## 3. Context managers (`with`)

**What it is:** an object that runs setup code when a `with` block starts and cleanup code when it ends,
**even if an error happens**. Python's `open()` is the classic one: the file is always closed.

**JS comparison:** like `try { ... } finally { conn.release() }`, packaged so you can't forget the `finally`.

**In this project:** the most important piece of database code.

```python
# app/database/connection.py
@contextmanager
def get_transaction():
    with _pool.connection() as conn:     # borrow a connection from the pool
        cur = conn.cursor()
        try:
            yield cur                    # the code inside "with" runs here
            conn.commit()                # no error -> save
        except Exception:
            conn.rollback()              # any error -> undo everything
            raise
        finally:
            cur.close()                  # always
```

Used by every repository method:

```python
with get_transaction() as cur:
    row = cur.execute(query, (entity_id,)).fetchone()
```

Two more:
- `BaseRepository._db_errors()` turns PostgreSQL constraint errors into app errors (409 or 400).
- `export_service.py` uses `with open(...)` so the CSV file is always closed.

**Why:** a write is all-or-nothing. If anything fails halfway, the rollback makes sure nothing is half-saved, and
the connection always goes back to the pool. Nobody can forget to commit, roll back or close.

---

## 4. Generators (`yield`)

**What it is:** a function with `yield` produces values **one at a time**, only when asked. It pauses at each
`yield` and continues from there on the next request. It doesn't build the whole list in memory.

**JS comparison:** the same as JS generator functions `function*` with `yield`. Python uses them much more.
A generator expression `(e for e in items if ...)` is like a lazy `.filter()`.

**In this project:**

```python
# app/services/export_service.py: CSV rows produced one by one
def expense_rows(expenses):
    yield CSV_HEADER
    for e in expenses:
        yield [e.id, e.expense_date.isoformat(), ...]

writer.writerows(expense_rows(expenses))    # the writer pulls rows as it writes
```

```python
# app/services/report_service.py: filter one month lazily
def expenses_in_month(expenses, year, month):
    for e in expenses:
        if e.is_in_month(year, month):
            yield e
```

`get_transaction()` above is also a generator: `@contextmanager` uses its `yield` as the point where the
`with` block runs.

**Why:** memory stays small even for a very large export: only one row exists at a time.

---

## 5. `Decimal` for money

**What it is:** `float` stores numbers in binary, so most decimals are approximations: `0.1 + 0.2` gives
`0.30000000000000004`. `Decimal` (standard library `decimal` module) stores exact decimal digits.

**JS comparison:** JS `Number` has the same float problem. In Node you'd use a library like `decimal.js`, or
store paise as integers. Python has `Decimal` built in.

**In this project, money is never a float, end to end:**

| Place | How |
| --- | --- |
| Request | Amount accepted as text `"2450.75"` (or a number, converted with `Decimal(str(value))`) |
| Validator | `parse_amount()` in `app/validators/rules.py`: rejects text, `NaN`, `Infinity`, `<= 0`, too large |
| Model | `Money` class in `app/models/money.py`: `Decimal` rounded to 2 places, `ROUND_HALF_UP` |
| Database | `NUMERIC(12,2)` column (exact) |
| Response | Sent as a string `"2450.75"` so JSON clients don't turn it into a float |

```python
Money("0.10") + Money("0.20") == Money("0.30")    # True. With floats this is False.
```

**Why:** totals and balances must be exact to the paisa. A rounding error in a finance app is a real bug.

---

## 6. Packages and modules

**What it is:** every `.py` file is a **module**. A folder of modules with an `__init__.py` is a **package**.
You import with dots: `from app.models.money import Money`. `__init__.py` runs once, the first time the package
is imported.

**JS comparison:** a module is like a JS file with `export`; `import x from "./x.js"` ≈ `from package import x`.
`requirements.txt` ≈ `package.json` dependencies; `.venv` ≈ `node_modules`. `python -m app.main` ≈ `node app/main.js`.

**In this project:**

```
minihttp/      # package 1: the mini framework (never imports from app/)
app/           # package 2: the application
  __init__.py  # APP_NAME = "Expense Manager", __version__ = "0.1.0"
  config/  routes/  services/  validators/  models/  database/  utils/
```

- `app/__init__.py` holds the app name and version, used by `/health` and the start-up log.
- `minihttp` uses **relative imports** (`from .errors import AppError`), so it can be copied to another project.

**Why:** each folder is one layer, so it is clear where new code goes. Keeping `minihttp` separate means the
framework is reusable and can't depend on app code.

---

## 7. Parameterized SQL

**What it is:** the SQL text has placeholders (`%s`); the values are sent **separately** to PostgreSQL. The database
never treats a value as SQL code, so SQL injection can't happen.

**JS comparison:** the same as `mysql2`'s `connection.execute("SELECT * FROM users WHERE id = ?", [id])`.

**In this project:**

```python
# ✅ what every repository does
cur.execute("SELECT * FROM expenses WHERE id = %s", (expense_id,))

# ❌ never: user input becomes part of the SQL text
cur.execute(f"SELECT * FROM users WHERE email = '{email}'")   # email = "' OR 1=1 --" leaks every row
```

Table and column names can't be `%s` parameters, so they use `sql.Identifier(...)`, which quotes them safely
(`app/database/repositories/base_repository.py`).

**Why:** SQL injection is one of the most common security holes (OWASP Top 10). Parameters close it completely,
and the code is cleaner: no quoting or escaping by hand.

---

## 8. Connection pooling

**What it is:** opening a database connection is slow (network + login). A **pool** keeps a few connections open
and lends one to each request, then takes it back.

**JS comparison:** the same as `mysql2.createPool({ connectionLimit: 5 })` or `pg.Pool` in Node.

**In this project:**

```python
# app/database/connection.py: opened once at start-up by app/main.py
_pool = ConnectionPool(kwargs={...}, min_size=1, max_size=5, open=True)

# get_transaction() borrows one:  with _pool.connection() as conn: ...
```

- Size 1 to 5 connections. The server is multi-threaded (`ThreadingHTTPServer`), and the pool is thread-safe.
- `close_pool()` closes them at shutdown.
- `/health` borrows a connection with a 2-second timeout and runs `SELECT 1`.

**Why:** fast responses (no new login per request), and a hard limit so a traffic spike can't open hundreds of
connections and overload PostgreSQL.

---

## 9. How a web framework works inside (`minihttp/`)

**What it is:** every framework (Express, Flask, FastAPI, Django) does the same 5 jobs. I wrote each one myself:

| Job | Our file | Express / Flask equivalent |
| --- | --- | --- |
| Accept HTTP connections | `http.server.ThreadingHTTPServer` (standard library) | Node `http` module / Werkzeug |
| Parse the request | `minihttp/request.py`: path, query, JSON body, 1 MB limit | `req.query`, `req.body` / `request.json` |
| Match URL to code | `minihttp/router.py`: `{id:int}` → regex, first match wins, 404 / 405 | `app.get("/x/:id")` / `@app.route` |
| Build the response | `minihttp/response.py`: status, JSON body, headers | `res.status(201).json(...)` |
| Handle errors centrally | `minihttp/handler.py`: `AppError` → JSON; others → logged 500 | Express error middleware / `@app.errorhandler` |

`make_handler(router)` uses a **closure**: `http.server` needs a class, so the router is captured inside a class
built by a function.

**Why:** after building it, I understand what a framework does for us, and I can debug any framework because I
know the steps underneath.

---

## 10. Core Python vs a framework: pros and cons

**Why core Python here:** this is a **learning POC**. The goal was to learn Python and understand how web APIs work
inside, not to ship a product fast.

### Pros of core Python (what we did)

| Pro | Explanation |
| --- | --- |
| Deep learning | Routing, parsing, errors and JSON are written by hand, so nothing is "magic" |
| No outside dependencies | Only `psycopg` + `psycopg_pool`; smaller attack surface, nothing to upgrade |
| Full control | Every behaviour (error shape, 405 with `Allow`, paging limits) is our own decision |
| Small and fast to start | No framework start-up cost; the whole framework is about 5 small files |
| Transferable knowledge | Flask, FastAPI and Express all do the same 5 jobs; now I know them |

### Cons of core Python (why not for production)

| Con | Explanation |
| --- | --- |
| More code to write and maintain | Routing, validation, error handling: all our own code, all our own bugs |
| Missing features | No authentication, CORS, middleware chain, OpenAPI / Swagger docs, rate limiting |
| `http.server` is not production-grade | Python docs say it is for development; no HTTPS, limited performance and hardening |
| Security is on us | Frameworks have years of security fixes; ours has only what we wrote |
| Harder for a team | New developers know Flask / FastAPI / Django, not `minihttp` |
| Slower to add features | Frameworks give validation (Pydantic), admin panels, ORMs, testing tools for free |

### Framework options, if this became a real product

| Framework | Best for | Notes |
| --- | --- | --- |
| **FastAPI** | REST APIs | Validation with Pydantic, automatic Swagger docs, async; closest to this POC's style |
| **Flask** | Small to medium apps | Minimal, decorator routes like ours (`@app.route`) |
| **Django + DRF** | Large apps | Batteries included: ORM, admin panel, auth, migrations |

**Moving to FastAPI would be easy:** services, validators, models and repositories never touch requests or
responses (they only use the error classes from `minihttp/errors.py`). So mainly the route files and `main.py`
would change, plus one FastAPI error handler that maps our error classes to their status codes.

---

## 11. Likely questions and short answers

| Question | Short answer |
| --- | --- |
| Why no framework? | It's a learning POC. I wanted to learn how routing, parsing and error handling work inside. For production I'd use FastAPI. |
| Is this production-ready? | No. `http.server` is for development, and there's no authentication or HTTPS. The layers are production-style, so moving to FastAPI would mostly change the route files. |
| What is a decorator? | A function that wraps or registers another function. `@group.get("/x")` registers a route, like `app.get()` in Express. |
| What is a context manager? | A `with` block that always runs cleanup. `get_transaction()` commits on success and rolls back on any error. |
| Generator vs list? | A list holds everything in memory; a generator yields one item at a time. Good for big exports. |
| Why `Decimal` and not `float`? | Floats are approximations (`0.1 + 0.2 = 0.30000000000000004`). Money must be exact. |
| How do you stop SQL injection? | Values always go as `%s` parameters, separate from the SQL text. Names use `sql.Identifier`. |
| Why a connection pool? | Opening connections is slow. The pool keeps 1 to 5 open and reuses them across threads. |
| `@classmethod` vs `@staticmethod`? | `@classmethod` gets the class (`cls`), used for alternate constructors like `from_dict`. `@staticmethod` gets nothing, it's a plain function grouped in the class. |
| What is `self`? | The current object, like `this` in JS, but written explicitly as the first parameter. |
| What does `__init__.py` do? | Marks a folder as a package and runs once on the first import. Ours holds the app name and version. |
| What is dependency injection here? | Services get their repository passed in (`ExpenseService(ExpenseRepository(), ...)`), so storage can be swapped or faked in tests. |
| Is the server multi-threaded? | Yes. `ThreadingHTTPServer` gives each request a thread; the pool is thread-safe. |
| What would you add next? | Authentication (JWT), automated tests, FastAPI migration, Docker, and a budgets API. |
