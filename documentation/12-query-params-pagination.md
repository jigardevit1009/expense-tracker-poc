# Step 12: Query parameters, filters and pagination

**Phase 3, HTTP API.** Files: `app/core/request.py` (`get_int`), `app/services/expense_service.py` (`list_expenses` with filters and paging), `app/routes/expense_routes.py` (list route, `_parse_month`).

## Why
Without paging, `GET /api/expenses` returns every row. With thousands of expenses that is slow and wasteful. Clients ask for one page and a filter instead:
```
GET /api/expenses?page=2&size=3&category_id=1&user_id=1&month=2026-12
→ {"data": [...], "count": 3, "page": 2, "pages": 3, "size": 3, "total": 7}
```
| Field | Meaning |
|---|---|
| `data` | The expenses on this page (newest first) |
| `count` | Items on this page |
| `page` / `size` | The page asked for, and items per page |
| `pages` | Number of pages: `ceil(total / size)` |
| `total` | Items matching the filters, across all pages |

## Query parameters
| Param | Rule | Bad value |
|---|---|---|
| `page` | int, default 1, ≥ 1 | 400 |
| `size` | int, default 20, 1–100 (a cap, so nobody can request everything at once) | 400 |
| `category_id`, `user_id` | int ≥ 1, optional (missing = no filter) | 400 |
| `month` | `YYYY-MM`, optional | 400 "must look like 2026-12" |

## Python vs JavaScript
| Task | Express | Python (this project) |
|---|---|---|
| Read an int param | `parseInt(req.query.page) \|\| 1` (bad input silently becomes `NaN` or 1) | `request.get_int("page", default=1, minimum=1)` (bad input → 400) |
| Filter | `arr.filter(e => e.userId === 2)` | `[e for e in expenses if e.user_id == 2]` |
| One page | `arr.slice(start, end)` | `expenses[start:end]` |
| Return two values | `return [items, total]` + `const [items, total] = ...` | `return items, total` + `items, total = ...` (a tuple) |
| Round up | `Math.ceil(7 / 3)` | `from math import ceil` → `ceil(7 / 3)` |

## Key ideas
- **Where each piece lives:** `get_int` is generic (any API reads ints from the query), so it is in `core/`. `_parse_month` is our own date format, so it is in the routes. Filtering and paging are business logic, so they are in the service. In Phase 4 the repository does the same work in SQL (`WHERE`, `LIMIT`, `OFFSET`).
- **`start = (page - 1) * size`**: the same formula as SQL `OFFSET`.
- **Slicing never raises an error:** `[1, 2, 3][9:12]` is `[]` (a single index `[9]` would raise `IndexError`). So `?page=99` returns an empty page, not a crash. JS `slice` behaves the same.
- **`is not None`, not a truthiness check:** a missing filter is `None`. `if category_id:` would also treat `0` as missing.
- **Tuple sort key:** `key=lambda e: (e.expense_date, e.id)` sorts by date, then id as a tie-breaker; `reverse=True` puts the newest first.
- **Reuse:** the month filter uses the `expenses_in_month` generator from Step 7. `list(...)` is needed because a generator has no `len()` and can't be sliced.
- **`from math import ceil` vs `import math`:** the first gives you `ceil(...)`, the second `math.ceil(...)`. Mixing them gives a `NameError`.

## Common mistakes (from this step)
| Mistake | Problem | Fix |
|---|---|---|
| Missing comma in a parameter list (`user_id=None year=None`) | `SyntaxError`: the module can't be imported, so the server doesn't start | Add the comma |
| `from math import ceil` then `math.ceil(...)` | `NameError` → every list request returns 500 | Use `ceil(...)`, or `import math` |
| Writing the page count into `"page"` | The client loses its current page number (`page=2` reported as 3) | Two keys: `"page": page`, `"pages": ceil(total / size)` |
| Thinking `size`'s maximum limits `page` | `maximum=100` applies only to `size`; `page` has only `minimum=1` | — |
| Edits not saved in the editor | The server and tests still run the old file | Save (Ctrl+S): a ● on the tab means unsaved |
