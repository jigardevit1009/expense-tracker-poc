# Python standards (Python 3.14, stdlib only + psycopg)

Source: CLAUDE.md "Code style (25 Dec)" + the code in `app/` and `minihttp/`.

## Modules and docstrings
- Every module starts with a docstring that says what it is for.
  ✅ `"""Business rules for expenses. Knows nothing about HTTP or SQL (it only calls the stores)."""` (`app/services/expense_service.py:1`)
  ❌ a module whose first line is `import ...`
- Every class and public function has a one-line docstring (more lines only for non-obvious behaviour).
  ✅ `def get_expense(self, expense_id):` + `"""One expense, or NotFoundError (404)."""`

## Imports
- Group imports: stdlib → third-party (`psycopg`) → `minihttp` → `app`, one blank line between groups.
  ✅ `from contextlib import contextmanager` / `from psycopg import errors, sql` / `from minihttp.errors import ...` / `from app.database.connection import get_transaction` (`base_repository.py:15-21`)
  ❌ `from app...` above `from psycopg ...`
- Inside `minihttp/` use relative imports only.
  ✅ `from .errors import AppError` (`minihttp/handler.py`)
  ❌ `from app.config.settings import settings` inside `minihttp/`

## Layers
- Route functions read the request, call one service method and return `Response`.
  ✅ `expense = service.get_expense(request.path_params["id"])` then `return Response(200, expense.to_dict())` (`app/routes/expense_routes.py:35-36`)
  ❌ SQL or validation code inside a route function
- Services receive their stores in `__init__` (dependency injection); they never import a repository class.
  ✅ `def __init__(self, store, category_store):` (`app/services/expense_service.py:15`)
  ❌ `self.store = ExpenseRepository()` inside a service
- Repositories subclass `BaseRepository` and set `table`, `columns`, `model`, `label`, `to_values()`.
  ✅ `class UserRepository(BaseRepository): table = "users"` (`base_repository.py:3-8`)

## Models
- Models offer `from_dict`, `from_row`, `to_dict`, `__repr__`; money fields hold `Decimal` / `Money`.
  ✅ `Money("10.50") + Money("5") == Money("15.50")` (`tests/unit/test_money.py:13`)
  ❌ `amount = float(data["amount"])`

## Functions
- No mutable default arguments.
  ✅ `def list_expenses(self, category_id=None, ...)`
  ❌ `def list_expenses(self, filters={})`
- Use keyword arguments when a call passes more than 3 values.
  ✅ `self.store.find_page(user_id=user_id, category_id=category_id, ...)` (`expense_service.py:22-26`)
  ❌ `self.store.find_page(user_id, category_id, year, month, min_amount, page, size)`
- Context managers for resources: `with get_transaction() as cur:` and `with open(...)`.
  ✅ `with get_transaction() as cur:` (`base_repository.py:74`)
  ❌ `conn = pool.getconn()` without a matching release

## Naming
| Thing | Style | Example |
| --- | --- | --- |
| module / function / variable | `snake_case` | `expense_service.py`, `list_expenses` |
| class | `PascalCase` | `ExpenseRepository` |
| constant | `UPPER_SNAKE` | `MAX_PAGE_SIZE` |
| private helper | `_leading_underscore` | `_check_category_owner` |
