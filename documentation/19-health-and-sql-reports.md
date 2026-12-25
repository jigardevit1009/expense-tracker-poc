# Step 19: Health check and SQL reports

## Files
| File | Change |
|---|---|
| `app/database/connection.py` | `check_database(timeout=2)`: `SELECT 1` on a pooled connection; any error → `False` |
| `app/routes/health_routes.py` | new: `GET /health` |
| `app/database/repositories/report_repository.py` | new: `category_totals`, `monthly_totals`, `total_amount` |
| `app/services/report_service.py` | `ReportService` class added below the Step 6 in-memory functions |
| `app/routes/report_routes.py` | new: 3 report endpoints, `_required_user_id`, `_parse_date` |
| `app/main.py` | registers `health_routes` and `report_routes` |

## Endpoints
| Method | Path | Result |
|---|---|---|
| GET | `/health` | 200 `{"status": "ok", "database": "up", ...}`; **503** `{"status": "degraded", "database": "down"}` |
| GET | `/api/reports/category-expenses?user_id&from&to` | one row per category (also those with no expenses), biggest first, + `total` |
| GET | `/api/reports/monthly-expenses?user_id&year` | all 12 months (zeros filled in), + `total`; `year` defaults to the current year |
| GET | `/api/reports/balance?user_id&from&to` | `income`, `expense`, `balance` |

Errors: missing `user_id` → 400; unknown user → 404; a bad date, `from` after `to`, or a year outside 2000–2100 → 400.

## Key ideas
- **Let the database aggregate.** `GROUP BY` + `SUM` + `COUNT` send back only the results, not every row (compare with Step 6's `reduce` / `defaultdict`).
- **`LEFT JOIN` + `COALESCE(SUM(...), 0)`** keeps categories with no expenses, with a total of 0.00. The date filter goes in `ON`, not `WHERE`; in `WHERE` it would drop those categories again.
- **SQL + Python together:** SQL returns only the months that have data; a dict comprehension and a list comprehension over `range(1, 13)` fill in the empty months.
- **Index-friendly ranges:** `expense_date >= '2026-01-01' AND < '2027-01-01'` uses the `(user_id, expense_date)` index; `EXTRACT(YEAR FROM ...) = 2026` cannot.
- **Safe dynamic SQL:** the f-string / `sql.SQL` only joins fixed text we wrote; table and column names use `sql.Identifier`; values always go in as `%s` params, in the same order as in the text.
- **Health check:** a 2-second pool timeout (the default is 30 s), and the check reports the error instead of raising.

## Verified (25 Dec, real database, read-only)
- Category report for user 1: total 68659.00 (December: 21809.75).
- Monthly report: Oct 22469.50, Nov 24379.75, Dec 21809.75, total 68659.00. It matches the category total.
- Balance: user 1 → 237000.00 − 68659.00 = 168341.00; December → 75000.00 − 21809.75 = 53190.25; user 2 → 49151.00; a future range → 0.00.
- 400/404 cases, and `/health` → 503 with the pool closed. Unit tests OK.
