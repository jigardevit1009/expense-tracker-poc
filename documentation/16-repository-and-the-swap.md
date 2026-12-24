# Step 16: The repository, and the one-line swap to PostgreSQL

**Phase 4, PostgreSQL.** Files: `app/database/repositories/base_repository.py`, `app/database/repositories/expense_repository.py`, `app/models/expense.py` (`from_row`), `app/routes/expense_routes.py` (the swap), `app/main.py` (pool open/close).

## The swap
```python
service = ExpenseService(FileExpenseStore())     # before
service = ExpenseService(ExpenseRepository())    # after: the only change in the routes
```
`ExpenseRepository` has the same 5 methods as `FileExpenseStore` (`find_all`, `find_by_id`, `create`, `update`, `delete`), so the service works unchanged.

| File | Changed? |
|---|---|
| `base_repository.py`, `expense_repository.py` | New |
| `models/expense.py` | +`from_row` (DB rows have real `date`/`Decimal` types, not strings) |
| `routes/expense_routes.py` | 1 line (+ import) |
| `main.py` | `open_pool()` at startup, `close_pool()` on shutdown |
| `services/expense_service.py`, validators, `core/`, other route functions | **No change** |

This is layering + dependency injection paying off: the storage technology changed and the business rules and HTTP layer did not notice.

## `BaseRepository`: generic CRUD written once
A subclass only sets 4 class attributes and one method:
```python
class ExpenseRepository(BaseRepository):
    table = "expenses"
    columns = ("user_id", "category_id", "amount", "description", "expense_date")
    model = Expense
    label = "Expense"

    def to_values(self, expense):
        return (expense.user_id, expense.category_id, expense.amount.amount,
                expense.description, expense.expense_date)
```
| Spring / Node | This project |
|---|---|
| `interface ExpenseRepository extends JpaRepository<Expense, Long>` | `class ExpenseRepository(BaseRepository)` |
| Abstract method | `raise NotImplementedError` in `to_values` |

| Method | SQL | Not found |
|---|---|---|
| `find_all()` | `SELECT * FROM "expenses" ORDER BY id` | — |
| `find_by_id(id)` | `SELECT * ... WHERE id = %s` | `fetchone()` is `None` → 404 |
| `create(e)` | `INSERT INTO "expenses" (cols) VALUES (%s, ...) RETURNING *` | — |
| `update(e)` | `UPDATE "expenses" SET col = %s, ... WHERE id = %s RETURNING *` | no row returned → 404 |
| `delete(id)` | `DELETE ... WHERE id = %s` | `cur.rowcount == 0` → 404 |

## Safe names: `psycopg.sql`
`%s` is only for **values**: PostgreSQL plans the query (tables, columns) before values arrive, so a table name can't be a parameter. An f-string would reopen SQL injection.
| Part of the SQL | Insert it with |
|---|---|
| Value | `%s` + parameter tuple |
| Table / column name | `sql.Identifier(...)` (quoted and escaped as one name) |
| Fixed SQL words | `sql.SQL("...")` |

## Other new Python
- **Class attributes as configuration:** the base class reads `self.table`; Python finds it on the subclass (inheritance + polymorphism, like `status_code` on `NotFoundError`).
- **`(*self.to_values(entity), entity.id)`:** unpack the values and append the id for `WHERE id = %s`, like JS `[...values, id]`.
- **`RETURNING *`:** the saved row (new id, timestamps) comes back from the same statement.
- **`cur.rowcount`:** rows affected by the last statement.

## Database errors → HTTP errors
`create`/`update` catch `psycopg.errors.ForeignKeyViolation` (e.g. category 99) and raise `ValidationError` → **400** "Expense refers to a record that does not exist" (it was a 500 before).
Order of events: `cur.execute` raises → `get_transaction()` rolls back and **re-raises** (Step 15) → the repository's `except` turns it into `ValidationError` → `core/handler.py` sends 400. Each layer has one job: consistent data, app-level error, HTTP response.

## Verified (through the real router, data back to 18 rows afterwards)
| Request | Result |
|---|---|
| `GET ?size=5`, `?user_id=2`, `?month=2026-11&category_id=1` | 200, data from PostgreSQL |
| `GET /2` / `GET /999` | 200 / 404 |
| `POST` / `PUT` / `PUT /999` | 201 / 200 / 404 |
| `POST` or `PUT` with category 99 | 400 |
| `DELETE` twice | 204, then 404 |

## Still in Python (Step 16b)
`list_expenses` still loads all rows with `find_all()` and filters/pages in Python. Next: move filters and paging into SQL (`WHERE`, `LIMIT`, `OFFSET`, `COUNT(*)`).

## Common mistakes
| Mistake | Problem | Fix |
|---|---|---|
| `SELECT * FROM %s` | Syntax error: names can't be parameters | `sql.Identifier(table)` |
| f-string for a table name | SQL injection risk | `sql.Identifier` |
| `Expense.from_dict(row)` for DB rows | `date.fromisoformat()` fails on a real `date` | `Expense.from_row(row)` |
| Passing `Money` to psycopg | psycopg can't adapt it | `expense.amount.amount` (a `Decimal`) |
| Not catching `ForeignKeyViolation` | Client mistake becomes a 500 | Translate to `ValidationError` (400) |
