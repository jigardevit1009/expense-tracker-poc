# Performance — Expense POC (API + PostgreSQL)

## Queries
- Filter, page and aggregate in SQL, not in Python.
  ✅ `ExpenseRepository.find_page(...)` → `WHERE ... ORDER BY ... LIMIT %s OFFSET %s` + `COUNT(*)` (`base_repository._find_page`)
  ❌ `[e for e in repo.find_all() if e.user_id == user_id][start:end]`
- Reports use one grouped query per report.
  ✅ `ReportRepository.monthly_totals` → `EXTRACT(MONTH ...)` + `GROUP BY`
  ❌ one `SELECT SUM(...)` per month in a Python loop
- No N+1: never run a query inside a loop over rows; join or fetch the ids in one `WHERE id = ANY(%s)`.
  ❌ `for e in expenses: category_repo.find_by_id(e.category_id)`
- New filters on large tables match an index in `schema.sql` (`idx_expenses_user_date (user_id, expense_date)`, `idx_expenses_category`, `idx_incomes_user_date`); a new frequent filter adds an index in the same change.

## Large lists
- Every list endpoint pages on the server with `read_paging` (default 20, max 100, `app/routes/helpers.py:8-9`); the max-size rule itself: `security-checklist.md › C5` (pagination).
  ❌ `GET /api/expenses` returning every row
- Exports stream rows with a generator instead of building a full list.
  ✅ `yield` one row at a time in `export_service.expense_rows` (`app/services/export_service.py:8-16`)

## Connections
- Use the pool through `get_transaction()`; never open a raw connection per request in app code.
  ✅ `with get_transaction() as cur:`
  ❌ `psycopg.connect(...)` inside a repository method
- Pool size is set in `open_pool()` (min 1, max 5, `app/database/connection.py`); change it only with a measured reason.
- Keep one transaction per request short: no network calls or `time.sleep` inside `with get_transaction()`.

## Measuring
- Time a slow function with `@log_execution_time` (`app/utils/decorators.py`) and read `logs/app.log`; remove it again if it was only for a test.
  ✅ `FileExpenseStore.create took 1.20 ms` in the log
- Money maths stays `Decimal`; never convert to `float` for speed.
