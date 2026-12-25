# Step 16b: Filters and paging in SQL

**Phase 4, PostgreSQL.** Files: `app/database/repositories/expense_repository.py` (`find_page`), `app/services/expense_service.py` (`list_expenses` delegates), `app/routes/expense_routes.py` (`min_amount`, keyword arguments).

## Why
Before: PostgreSQL sent **all** rows to Python, which filtered and sliced them. With a million rows, Python would load a million rows to return 5.
After: the database filters and pages; only the rows of one page travel to Python.

| Python version (Step 12) | SQL version |
|---|---|
| `[e for e in expenses if e.user_id == 2]` | `WHERE user_id = %s` |
| `expenses_in_month(...)` | `WHERE expense_date >= %s AND expense_date < %s` |
| `sort(key=..., reverse=True)` | `ORDER BY expense_date DESC, id DESC` |
| `expenses[start:start + size]` | `LIMIT %s OFFSET %s` |
| `len(expenses)` | `SELECT COUNT(*)` |

## Building the `WHERE` clause
Two lists grow together: a condition with `%s`, and its value.
```
?user_id=1&min_amount=10000
conditions = ["user_id = %s", "amount >= %s"]
params     = [1,              10000]
→ SELECT * FROM expenses WHERE user_id = %s AND amount >= %s
  ORDER BY expense_date DESC, id DESC LIMIT %s OFFSET %s      params: [1, 10000, 20, 0]
```
- `" AND ".join(conditions)` = JS `conditions.join(" AND ")`. No filters → no `WHERE`.
- **Safe:** the f-string only inserts `where`, which is built from fixed text in our code. User values go only through `params`.

| Code | Safe? |
|---|---|
| `conditions.append("amount >= %s")` + `params.append(min_amount)` | ✅ |
| `conditions.append(f"amount >= {min_amount}")` | ❌ SQL injection |

## Month as a date range
`expense_date >= 2026-12-01 AND expense_date < 2027-01-01`:
- uses the `(user_id, expense_date)` index (a function such as `EXTRACT(MONTH ...)` would check every row),
- `< first day of next month` works for 28/30/31-day months; December → January of the next year.

## Two queries, one transaction
`COUNT(*)` gives `total` (for `pages`); the page query returns only `size` rows, starting at `(page - 1) * size`. Always `ORDER BY` before `LIMIT`, otherwise pages can overlap.

## Filters
| Param | SQL |
|---|---|
| `user_id` | `user_id = %s` |
| `category_id` | `category_id = %s` |
| `month=YYYY-MM` | `expense_date >= %s AND expense_date < %s` |
| `min_amount` (int ≥ 1) | `amount >= %s` |

Adding a filter = one `if` block in `find_page`, a parameter passed through the service, and one `get_int` in the route.

## Verified (same results as the Python version)
| Query | ids | total |
|---|---|---|
| `?size=5` | 15, 14, 18, 13, 17 | 18 |
| `?user_id=2` | 18, 17, 16 | 3 |
| `?month=2026-11&category_id=1` | 9, 7 | 2 |
| `?month=2026-12&user_id=1&size=3&page=2` | 12, 11 | 5 |
| `?user_id=1&min_amount=10000` | 11, 6, 1 (rent) | 3 |
| `?month=2026-09` | — | 0 |
| `?min_amount=0` / `abc` | 400 | — |

## Notes
- The service call uses **keyword arguments**: with 7 parameters, a positional call breaks silently if the order changes.
- `FileExpenseStore` has no `find_page`, so the service now needs the PostgreSQL repository. Supporting both would require `find_page` in both (the "same interface" rule).
