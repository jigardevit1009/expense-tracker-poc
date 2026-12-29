# Deep dive: how everything works, and why

This file is for demo preparation. It explains the flow, every important decision ("why this, why not that"),
and the core Python concepts with small examples you can run.

**Read in this order:** Part 1 → Part 2 → Part 3 → Part 6 → Part 7. Read Parts 4 and 5 if you have more time.

| Part | Topic |
| --- | --- |
| 1 | The whole project in 2 minutes |
| 2 | What happens when the server starts |
| 3 | What happens for one request, step by step |
| 4 | Every layer in detail |
| 5 | Database: how it works |
| 6 | Core Python concepts with examples |
| 7 | Weak points you may be asked about |
| 8 | Why / why not: quick answers |

---

## Part 1. The whole project in 2 minutes

It is a REST API for expenses and income. A client (Postman, a website, a mobile app) sends an HTTP request.
The server answers with JSON.

```
Client (Postman)
   │  HTTP request
   ▼
ThreadingHTTPServer        (Python standard library: accepts the connection)
   ▼
minihttp/handler.py        (builds a Request object, catches all errors)
   ▼
minihttp/router.py         (which function handles this URL?)
   ▼
app/routes/                (read the request, call the service, send a reply)
   ▼
app/services/              (business rules; uses validators and models)
   ▼
app/database/repositories/ (SQL only)
   ▼
PostgreSQL
```

The answer travels back up the same way.

### Why layers? Why not write everything in one file?

One file would work. But then:

- To change the database, you must read HTTP code too.
- The same SQL and checks get copied many times.
- You can't test a business rule without starting a server.

With layers, **each layer has one job**, and it talks only to the layer below it.

| Layer | Knows about | Does NOT know about |
| --- | --- | --- |
| route | HTTP | SQL |
| service | business rules | HTTP, SQL |
| repository | SQL | HTTP |
| model | the shape of the data | HTTP, SQL |

One honest detail: services and repositories raise errors from `minihttp/errors.py`, and those errors carry
HTTP status codes. So "services don't know HTTP" means they never read a request or build a response.

---

## Part 2. What happens when the server starts

You run:

```
python -m app.main
```

### Why `-m app.main` and not `python app/main.py`?

`-m` runs the file **as a module inside the project**. Python puts the project root on the import path,
so `from app...` and `from minihttp...` work. With `python app/main.py`, Python puts the `app/` folder on the
path instead, and `from app.config...` fails with `ModuleNotFoundError`.

### The order of events

1. Python imports the package `app`, so `app/__init__.py` runs (`APP_NAME`, `__version__`).
2. Python runs `app/main.py`. Its `import` lines run first, top to bottom.
3. Importing `settings.py` creates `settings = Settings()`, which reads `.env`.
4. Importing each route file does two things:
   - creates the objects: `service = ExpenseService(ExpenseRepository(), CategoryRepository())`
   - runs the decorators: each `@group.get(...)` adds its function to the group's list
5. `if __name__ == "__main__":` is true, so `main()` runs.
6. `setup_logging()`: logs go to the console and `logs/app.log`.
7. `open_pool()`: opens the database connection pool.
8. `build_router()`: copies all routes from all groups into one `Router`.
9. `make_handler(router)`: builds the handler class.
10. `serve_forever()`: waits for requests until Ctrl+C.
11. On Ctrl+C: `finally` closes the server and the pool.

**Important point to say:** routes are registered **at import time**, not when a request comes.

---

## Part 3. One request, step by step

Example: create an expense.

```
POST /api/expenses
{"user_id": 1, "category_id": 2, "amount": "250.50", "expense_date": "2026-12-20"}
```

| Step | Where | What happens | What can go wrong |
| --- | --- | --- | --- |
| 1 | `ThreadingHTTPServer` | Starts a new thread for this connection | |
| 2 | `handler.py` → `do_POST` | Calls `_handle()` | |
| 3 | `request.py` → `from_handler` | Reads `Content-Length`, then reads that many bytes | 400 bad header, 413 body over 1 MB |
| 4 | `router.py` → `resolve` | Finds `create_expense` | 404 no path, 405 wrong method |
| 5 | `expense_routes.py` | Calls `request.json()` | 400 empty or broken JSON |
| 6 | `expense_service.py` → `_validate` | Body must be an object; validator checks all fields | 400 with all field errors |
| 7 | `_check_category_owner` | Loads category 2; it must belong to user 1 | 400 |
| 8 | `Expense.from_dict` | Text becomes real types: `Money`, `date` | |
| 9 | `base_repository.py` → `create` | Builds `INSERT ... RETURNING *` | 400 missing user, 409 duplicate |
| 10 | `connection.py` → `get_transaction` | Runs SQL; commit, or rollback on error | |
| 11 | `Expense.from_row` | Database row becomes an object again | |
| 12 | route | `Response(201, expense.to_dict())` | |
| 13 | `response.py` → `send` | Status line, headers, JSON bytes | |

### Types change on the way

This is a favourite deep-dive question.

| Stage | `amount` is | `expense_date` is |
| --- | --- | --- |
| Request body | bytes | bytes |
| After `request.json()` | `str` `"250.50"` | `str` `"2026-12-20"` |
| After `Expense.from_dict` | `Money` | `datetime.date` |
| Sent to database | `Decimal` | `date` |
| In PostgreSQL | `NUMERIC(12,2)` | `DATE` |
| In the JSON response | `str` `"250.50"` | `str` `"2026-12-20"` |

---

## Part 4. Every layer in detail

### 4.1 The server: `ThreadingHTTPServer`

It comes with Python. It listens on a port and, for each connection, creates a handler object in a new thread.
The handler calls `do_GET`, `do_POST` and so on, based on the HTTP method.

**Why threading?** With plain `HTTPServer`, one slow request blocks everyone else.

**Why not for production?** The Python documentation says `http.server` is not recommended for production:
it has only basic security checks.

### 4.2 `handler.py`: the closure and the central error handler

`http.server` wants a **class**, not an object. It creates a new object of that class for every connection.
So we can't pass the router into the constructor ourselves. The solution:

```python
def make_handler(router, max_body_bytes=1_000_000):
    class Handler(BaseHTTPRequestHandler):
        def _handle(self):
            ...router.resolve(request)...   # "router" comes from the outer function
    return Handler
```

The class **remembers** `router` even after `make_handler` has finished. That is a **closure**.

**Why not a global variable?** A global would tie `minihttp` to one router. With a closure you can create
two servers with two different routers.

The error handling:

```python
try:
    request = Request.from_handler(self, max_body_bytes)
    route_func = router.resolve(request)
    response = route_func(request)
except AppError as e:        # expected: 400, 404, 405, 409, 413
    response = Response(e.status_code, e.to_dict(), e.headers)
except Exception:            # a bug: log it, hide the details
    logger.exception(...)
    response = Response(500, {...})
response.send(self)
```

**Why hide details on 500?** A traceback shows file paths and code. Attackers can use that.

**Why one central place?** Without it, every route needs its own `try/except`.

### 4.3 `router.py`: how a URL finds its function

A route path is turned into a **regular expression** once:

```
/api/expenses/{id:int}   →   ^/api/expenses/(?P<id>\d+)$
```

- `^` start, `$` end: the whole path must match.
- `(?P<id>...)` a named group: we can read it as `id`.
- `\d+` one or more digits.

`resolve()` then:

1. Removes a trailing `/`.
2. Tries each route in order.
3. Path does not match → next route.
4. Path matches, method does not → remember the method.
5. Both match → convert `"5"` to `5`, save it in `request.path_params`, return the function.
6. Nothing matched: if some methods were remembered → **405**, else → **404**.

`GET /api/expenses/abc` gives **404**, because `\d+` does not match letters.

**Why regex, not `split("/")`?** One pattern handles matching, typing and extracting together.

**Limit:** routes are checked one by one. Fine for 26 endpoints; big frameworks use faster structures.

### 4.4 `request.py` and `response.py`

- `urlsplit` cuts `/api/users?page=2` into path `/api/users` and query `page=2`.
- `parse_qs` gives `{"page": ["2"]}`, a list, because a key can repeat. We keep the first value.
- We read exactly `Content-Length` bytes. Reading "everything" would wait forever on an open connection.
- `json.dumps(..., default=str)`: JSON does not know `Decimal` or `date`. `default=str` turns them into text.
- `ensure_ascii=False`: non-English text stays readable.

### 4.5 Routes (controllers)

A route function is short on purpose: **read → call service → reply**.

```python
@group.get("/{id:int}")
def get_expense(request):
    expense = service.get_expense(request.path_params["id"])
    return Response(200, expense.to_dict())
```

### 4.6 Services (business rules)

A service receives its repository from outside:

```python
class ExpenseService:
    def __init__(self, store, category_store):
        self.store = store
        self.category_store = category_store
```

This is **dependency injection**. **Why not create the repository inside the service?** Then the service is
stuck with PostgreSQL, and you can't give it a fake store in a test.

Rules that live in services:

| Rule | Where |
| --- | --- |
| Email is trimmed and lowercased | `user_service._clean` |
| Category owner can't change | `category_service.update_category` |
| Expense category must belong to the same user | `expense_service._check_category_owner` |
| 404 before 400 on update | `update_expense`, `update_income`, `update_category` |
| Report months with no data show `0.00` | `report_service._monthly` |

**Why is the category rule not in the database?** The foreign key only checks that the category **exists**,
not that it belongs to the same user.

### 4.7 Validators

They collect **all** errors in one dict, then raise once. **Why?** The user fixes everything in one try.

**Rounding:** `parse_amount` rounds to 2 places before the `> 0` check, the same way `Money` does.
So `0.001` is rejected with a 400 instead of being saved as `0.00`.

**Why check in Python if the database has constraints?** Python gives clear messages per field.
The database is the last safety net, for example when two requests arrive at the same moment.

**Why `isinstance(value, bool)` first?** In Python `True` is an `int`. Without this check `user_id: true`
would be accepted as `1`.

### 4.8 Models

Each model has three methods:

| Method | Direction |
| --- | --- |
| `from_dict` | request JSON → object |
| `from_row` | database row → object |
| `to_dict` | object → response JSON |

**Why classes, not plain dicts?** A typo like `expense.amont` fails immediately, and behaviour such as
`is_in_month` lives next to the data.

**Why not `@dataclass`?** It would remove the `__init__` boilerplate and is a good improvement. Writing the
classes by hand showed how classes work.

---

## Part 5. Database: how it works

### 5.1 Tables

```
users (1) ──< categories (many)
users (1) ──< expenses   (many) >── (1) categories
users (1) ──< incomes    (many)
```

| Rule in `schema.sql` | Meaning |
| --- | --- |
| `BIGSERIAL PRIMARY KEY` | The database creates the id |
| `email UNIQUE` | No two users with the same email |
| `UNIQUE (user_id, name)` | Category name is unique **per user** |
| `ON DELETE CASCADE` | Delete a user → their data is deleted too |
| `ON DELETE RESTRICT` | Can't delete a category that has expenses |
| `CHECK (amount > 0)` | No zero or negative amount |
| `INDEX (user_id, expense_date)` | Fast search by user and date |
| Trigger `set_updated_at` | `updated_at` changes automatically on update |

### 5.2 Connection pool

Opening a connection costs time (network and login). The pool keeps 1 to 5 connections open. A request
**borrows** one and **returns** it. If all 5 are busy, the next request waits.

**Why max 5?** Enough for a demo, and it protects PostgreSQL from too many connections.

### 5.3 Transactions

A transaction means **all or nothing**.

```python
with _pool.connection() as conn:   # borrow
    cur = conn.cursor()
    try:
        yield cur                  # your SQL runs here
        conn.commit()              # success: save
    except Exception:
        conn.rollback()            # error: undo
        raise                      # and pass the error on
    finally:
        cur.close()                # always
```

**Why `raise` again?** Without it the error disappears and the client thinks the save worked.

### 5.4 SQL injection

```python
# Safe: the value travels separately from the SQL text
cur.execute("SELECT * FROM users WHERE email = %s", (email,))

# Unsafe: the value becomes part of the SQL
cur.execute(f"SELECT * FROM users WHERE email = '{email}'")
# email = "' OR '1'='1"  →  returns every user
```

`%s` can't be used for table or column names, so we use `sql.Identifier(...)` for them.

`report_repository.py` uses an f-string in one query. It is safe because the f-string joins only **fixed text
written by us**; the dates and user id are still `%s`.

Note: `(email,)` has a comma. `(email)` is just a string; `(email,)` is a tuple with one item.

### 5.5 `BaseRepository`

`create`, `find_by_id`, `update`, `delete` are the same for every table. They are written once. A subclass
only says:

```python
class ExpenseRepository(BaseRepository):
    table = "expenses"
    columns = ("user_id", "category_id", "amount", "description", "expense_date")
    model = Expense
    label = "Expense"
    def to_values(self, expense): ...
```

### 5.6 Two `with` blocks in one line

```python
with self._db_errors(), get_transaction() as cur:
```

The left one starts first and ends **last**. So on an error: the transaction rolls back first, then
`_db_errors` turns the database error into a friendly one (400 or 409).

### 5.7 Paging

```
page=3, size=20  →  LIMIT 20 OFFSET 40
```

One query counts the total, a second gets one page. **Why in SQL, not in Python?** Python would load every
row and then throw most of them away.

### 5.8 Why the month filter is a date range

```sql
-- used
expense_date >= '2026-12-01' AND expense_date < '2027-01-01'
-- not used
EXTRACT(MONTH FROM expense_date) = 12
```

A function on the column stops PostgreSQL from using the normal index. A range can use it.

### 5.9 Why `LEFT JOIN` and `COALESCE` in the category report

- `JOIN` would hide categories with no expenses. `LEFT JOIN` keeps them.
- Their sum is `NULL`. `COALESCE(SUM(e.amount), 0)` turns it into `0`.
- The date filter is in `ON`, not `WHERE`. In `WHERE` it would remove the empty categories again.

---

## Part 6. Core Python concepts with examples

To run any example: save it as `try.py` and run `python try.py`.

### 6.1 Variables are names, not boxes

```python
a = [1, 2]
b = a              # not a copy: two names, one list
b.append(3)
print(a)           # [1, 2, 3]

c = a.copy()       # a real (shallow) copy
c.append(4)
print(a)           # [1, 2, 3]
```

### 6.2 Mutable and immutable

| Mutable (can change) | Immutable (can't change) |
| --- | --- |
| `list`, `dict`, `set` | `int`, `str`, `tuple`, `float`, `Decimal`, `bool` |

```python
name = "ravi"
upper = name.upper()   # makes a NEW string
print(name, upper)     # ravi RAVI
```

A classic trap, the mutable default argument:

```python
def bad(item, box=[]):        # the list is created ONCE, when the function is defined
    box.append(item)
    return box

def good(item, box=None):
    if box is None:
        box = []
    box.append(item)
    return box

print(bad(1))     # [1]
print(bad(2))     # [1, 2]   <- surprise
print(good(1))    # [1]
print(good(2))    # [2]
```

In the project: `self.details = details or {}` and `headers or {}` make a new dict each time.

### 6.3 `list`, `tuple`, `dict`, `set`

| Type | Order | Duplicates | Change | Used in project for |
| --- | --- | --- | --- | --- |
| `list` | yes | yes | yes | SQL `conditions`, `params` |
| `tuple` | yes | yes | no | `columns`, SQL values |
| `dict` | yes (insert order) | keys no | yes | JSON data, errors |
| `set` | no | no | yes | not used much |

```python
found = {r["month"]: r for r in [{"month": 10, "total": 5}]}   # dict comprehension
print(found)          # {10: {'month': 10, 'total': 5}}
print(10 in found)    # True  (fast lookup by key)
```

### 6.4 `==` and `is`

`==` compares **values**. `is` compares **the same object**.

```python
x = [1]
y = [1]
print(x == y, x is y)    # True False
```

Use `is` for `None`: `if row is None:`.

### 6.5 Truthiness

These count as `False`: `None`, `0`, `""`, `[]`, `{}`, `set()`, `False`.

```python
description = "   "
description = (description or "").strip() or None
print(description)       # None
```

This exact line is in `category_service.py`: blank text becomes `NULL` in the database.

### 6.6 Comprehensions and generator expressions

```python
numbers = [1, 2, 3, 4]
print([n * 10 for n in numbers if n % 2 == 0])   # [20, 40]
print(sum(n for n in numbers))                   # 10  (no list is built)
```

JS: `numbers.filter(...).map(...)`.

### 6.7 `*` and `**`, `*args` and `**kwargs`

```python
def show(*args, **kwargs):
    print(args, kwargs)

show(1, 2, name="ravi")          # (1, 2) {'name': 'ravi'}

params = [5]
print([*params, 20, 0])          # [5, 20, 0]

data = {"name": "A"}
print({**data, "id": 7})         # {'name': 'A', 'id': 7}
```

In the project: `[*params, size, offset]`, `{**data, "id": expense_id}`, and `wrapper(*args, **kwargs)`.

### 6.8 Functions are objects, and closures

```python
def make_counter():
    count = 0
    def add():
        nonlocal count        # change the outer variable
        count += 1
        return count
    return add

counter = make_counter()
print(counter())    # 1
print(counter())    # 2
```

In the project: `make_handler(router)` and `compile_path` → `replace` (it fills `converters`).

**Scope rule (LEGB):** Python searches a name in Local → Enclosing → Global → Built-in.
`global _pool` in `connection.py` means "change the module variable, don't create a local one".

### 6.9 Classes

```python
class Account:
    bank = "ABC"                     # class attribute: shared by all

    def __init__(self, owner):       # runs when the object is created
        self.owner = owner           # instance attribute: one per object

    def hello(self):                 # self = this object
        return f"{self.owner} at {self.bank}"

print(Account("Ravi").hello())       # Ravi at ABC
```

In the project, `table`, `columns` and `label` are class attributes of the repositories.

### 6.10 The four OOP ideas

| Idea | Meaning | In the project |
| --- | --- | --- |
| Encapsulation | Data and its methods together, details hidden | `Money._amount` behind the `amount` property |
| Inheritance | A child gets the parent's code | `ExpenseRepository(BaseRepository)` |
| Polymorphism | Same call, different behaviour | `item.to_dict()` in `page_response` |
| Abstraction | Use it without knowing how it works | `get_transaction()` |

```python
class Animal:
    def speak(self):
        raise NotImplementedError     # child must write it

class Dog(Animal):
    def speak(self):
        return "Woof"

class Cat(Animal):
    def speak(self):
        return "Meow"

for animal in (Dog(), Cat()):
    print(animal.speak())             # Woof, then Meow
```

`to_values` in `BaseRepository` uses the same `NotImplementedError` idea.

`super()` calls the parent. In `errors.py`, `super().__init__(message)` runs `Exception`'s setup.

Python has no real private attributes. `_name` means "internal, please don't touch".

### 6.11 Instance, class and static methods

```python
class User:
    def __init__(self, name):
        self.name = name

    def greet(self):                  # needs the object
        return "Hi " + self.name

    @classmethod
    def from_dict(cls, data):         # needs the class, makes an object
        return cls(data["name"])

    @staticmethod
    def is_valid(name):               # needs neither
        return bool(name)

print(User.from_dict({"name": "Asha"}).greet())   # Hi Asha
print(User.is_valid(""))                          # False
```

### 6.12 `@property`

```python
class Circle:
    def __init__(self, r):
        self._r = r

    @property
    def area(self):
        return 3.14 * self._r ** 2

print(Circle(2).area)      # 12.56  (no brackets)
```

### 6.13 Dunder (magic) methods

```python
class Price:
    def __init__(self, value):
        self.value = value

    def __add__(self, other):
        return Price(self.value + other.value)

    def __eq__(self, other):
        return self.value == other.value

    def __lt__(self, other):
        return self.value < other.value

    def __repr__(self):
        return f"Price({self.value})"

print(Price(5) + Price(3))            # Price(8)
print(sorted([Price(9), Price(2)]))   # [Price(2), Price(9)]
```

| You write | Python calls |
| --- | --- |
| `a + b` | `a.__add__(b)` |
| `a == b` | `a.__eq__(b)` |
| `a < b` | `a.__lt__(b)` |
| `print(a)` | `a.__str__()`, or `__repr__` if missing |

**Why `__hash__` in `Money`?** When you define `__eq__`, Python removes the default hash. Without `__hash__`,
`Money` can't be a set item or dict key.

### 6.14 Decorators

A decorator takes a function and returns a function.

```python
import functools

def shout(func):
    @functools.wraps(func)          # keeps the original name
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs).upper()
    return wrapper

@shout                              # same as: greet = shout(greet)
def greet(name):
    return "hi " + name

print(greet("ravi"))                # HI RAVI
print(greet.__name__)               # greet
```

A decorator **with an argument** has one more level. This is how `@group.get("/x")` works:

```python
routes = {}

def get(path):                 # 1. takes the argument
    def decorator(func):       # 2. takes the function
        routes[path] = func
        return func            # unchanged: only registered
    return decorator

@get("/hello")
def hello():
    return "Hello"

print(routes["/hello"]())      # Hello
```

### 6.15 Context managers

The class way, to understand what `with` does:

```python
class Door:
    def __enter__(self):
        print("open")
        return self

    def __exit__(self, exc_type, exc, tb):
        print("close")
        return False          # False = do not hide errors

with Door():
    print("inside")
# open, inside, close
```

The short way, used in the project:

```python
from contextlib import contextmanager

@contextmanager
def door():
    print("open")
    try:
        yield                 # the "with" block runs here
    finally:
        print("close")

with door():
    print("inside")
```

### 6.16 Iterators and generators

```python
def count_to(n):
    for i in range(1, n + 1):
        print("making", i)
        yield i                 # pause here

gen = count_to(3)               # nothing printed yet
print(next(gen))                # making 1, then 1
print(next(gen))                # making 2, then 2
print(list(gen))                # making 3, then [3]
print(list(gen))                # []  (a generator can be used only once)
```

| `return` | `yield` |
| --- | --- |
| Ends the function | Pauses the function |
| One result | Many results, one at a time |

An **iterable** can be looped over (list, str). An **iterator** gives the next item with `next()`.
A generator is an easy way to make an iterator.

### 6.17 `lambda`, `map`, `filter`, `sorted`, `reduce`

```python
from functools import reduce

prices = [50, 10, 30]
print(list(map(lambda p: p * 2, prices)))          # [100, 20, 60]
print(list(filter(lambda p: p > 20, prices)))      # [50, 30]
print(sorted(prices, reverse=True))                # [50, 30, 10]
print(reduce(lambda total, p: total + p, prices, 0))   # 90
```

The project uses `filter`, `sorted` and `reduce` in `report_service.py`. It does **not** use `map`.

### 6.18 Exceptions

```python
def divide(a, b):
    try:
        result = a / b
    except ZeroDivisionError:
        print("can't divide by zero")
    else:
        print("result", result)      # only if no error
    finally:
        print("done")                # always

divide(4, 2)    # result 2.0, done
divide(1, 0)    # can't divide by zero, done
```

Your own exceptions:

```python
class AppError(Exception):
    status_code = 500

class NotFoundError(AppError):
    status_code = 404

try:
    raise NotFoundError("no user 9")
except AppError as e:                 # catches all children too
    print(e.status_code, e)           # 404 no user 9
```

**Why not `except:` alone?** It also catches Ctrl+C. `except Exception` does not.

### 6.19 `Decimal` and `float`

```python
from decimal import Decimal

print(0.1 + 0.2)                             # 0.30000000000000004
print(Decimal("0.1") + Decimal("0.2"))       # 0.3
print(Decimal("0.1") == Decimal(0.1))        # False: always build from a string
```

### 6.20 Modules, packages, imports

- One `.py` file = a **module**. A folder with `__init__.py` = a **package**.
- A module's code runs **only once**; later imports reuse it (cached in `sys.modules`). That is why
  `settings` is one shared object.
- `from .errors import AppError` is a **relative** import (same package).
- `__name__` is `"__main__"` when the file is run, and the module name when it is imported.
- A **virtual environment** (`.venv`) keeps this project's packages separate from other projects.

### 6.21 Threads and the GIL

Each request runs in its own thread. In standard CPython, the **GIL** lets only one thread run Python code
at a time. That is fine here, because a web API mostly **waits** for the network and database, and a waiting
thread releases the GIL. For heavy calculations you would use several processes.

**Are the shared objects safe?** Yes: services and repositories store no per-request data, and the pool is
thread-safe.

**Why not `async`?** `async` handles very many connections with fewer threads, but it needs an async server
and async database code. That is more complex than this project needs.

### 6.22 Python and Node.js

| Python | Node.js / JS |
| --- | --- |
| `self` | `this` |
| `__init__` | `constructor` |
| `None` | `null` / `undefined` |
| `dict` | object / `Map` |
| `list` | array |
| `with` | `try ... finally` |
| `pip`, `requirements.txt` | `npm`, `package.json` |
| `.venv` | `node_modules` |
| indentation | `{ }` |

---

## Part 7. Weak points you may be asked about

Knowing the limits shows that you understand the code. Answer directly, then say how you would fix it.

| # | Weak point | What happens | Fix |
| --- | --- | --- | --- |
| 1 | A very large id, e.g. `/api/expenses/99999999999999999999` | By reading the code, the database error is not handled → likely 500 | Limit the id size in the router or service |
| 2 | `update_user` validates before checking the user exists | Missing user + bad body gives 400; the other updates give 404 | Call `find_by_id` first |
| 3 | `min_amount` accepts whole numbers only | `min_amount=99.50` gives 400 | Parse it as `Decimal` |
| 4 | No authentication | Anyone can send any `user_id` | Login with tokens; take the user from the token |
| 5 | No automated tests in this copy | Changes are checked by hand | Add `pytest`, with fake stores for services |
| 6 | Some code is not used by the API | The in-memory report functions in `report_service.py` | Say they are learning steps kept for reference |

---

## Part 8. Why / why not: quick answers

| Question | Answer |
| --- | --- |
| Why Python? | Readable, strong standard library, popular for APIs and data work |
| Why no framework? | To learn what a framework does inside. For a real product I would use FastAPI |
| Why PostgreSQL, not a JSON file? | A file has no transactions or constraints, and two requests at once can overwrite each other |
| Why PostgreSQL, not MongoDB? | The data has clear relations and money totals; SQL fits well |
| Why raw SQL, not an ORM? | To see the real SQL. An ORM such as SQLAlchemy saves code in bigger projects |
| Why `psycopg`? | It is a widely used PostgreSQL driver for Python |
| Why a pool, not a new connection each time? | Faster, and the number of connections is limited |
| Why `PUT`, not `PATCH`? | `PUT` replaces the whole record, which is simpler to validate |
| Why 201 and 204? | 201 = created. 204 = done, nothing to send back |
| 400 vs 404 vs 409? | Bad input vs not found vs conflicts with existing data |
| Why `.env`? | Passwords stay out of the code and out of git |
| Why logging, not `print`? | Levels, timestamps, and output to a file |
| Why send money as a string? | Many JSON clients read numbers as floats |
| What would you do next? | Fix the points in Part 7, add login and tests, then move to FastAPI |

### A 30-second summary to say out loud

> "This is an expense API in core Python with PostgreSQL. A request goes from the server to my small router,
> then to a route, a service and a repository. Routes handle HTTP, services hold business rules, repositories
> hold SQL. Money is `Decimal`, queries are parameterized, and every write runs in a transaction. I built the
> framework myself to learn how frameworks work. For production I would add authentication and tests and use
> FastAPI."
