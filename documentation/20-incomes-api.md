# Step 20: Incomes API and the monthly-income report

The last resource. It follows the same pattern as Categories and Expenses, so almost everything is reused.

## Files
| File | Change |
|---|---|
| `app/models/income.py` | new: `Income(user_id, source, amount: Money, income_date: date, description=None, id=None)` |
| `app/validators/income_validator.py` | new: reuses `ExpenseValidator._parse_amount` / `_parse_date`, `MAX_AMOUNT`, `MAX_DESCRIPTION`; `source` required, up to 100 characters |
| `app/database/repositories/income_repository.py` | new: `find_page(user_id, source, year, month)`, newest first |
| `app/services/income_service.py` | new: trims `source`; a blank description becomes `None`; 404 first on PUT |
| `app/routes/income_routes.py` | new: CRUD under `/api/incomes` |
| `app/utils/dates.py` | new: `parse_month()` (moved out of `expense_routes.py`, now shared) and `month_range()` |
| `app/database/repositories/report_repository.py` | `monthly_totals(table, date_column, user_id, year)` works for both tables (`sql.Identifier`) |
| `app/services/report_service.py` | `monthly_expenses` and `monthly_income` share `_monthly()` |
| `app/routes/report_routes.py` | `GET /api/reports/monthly-income` |
| `app/main.py` | registers `income_routes` |

## Endpoints
| Method | Path | Result |
|---|---|---|
| GET | `/api/incomes?user_id&source&month&page&size` | 200, newest first (`source` matches exactly, ignoring case) |
| GET | `/api/incomes/{id}` | 200 or 404 |
| POST | `/api/incomes` | 201; 400 (every bad field listed; unknown user) |
| PUT | `/api/incomes/{id}` | 200; 404 (checked first); 400 |
| DELETE | `/api/incomes/{id}` | 204 or 404 |
| GET | `/api/reports/monthly-income?user_id&year` | 12 months + total; 400 / 404 |

## Key ideas
- **Reuse instead of copy:** income amounts and dates follow the same rules as expenses, so the validator calls the expense helpers. Month parsing moved to `app/utils/dates.py`, so the expense and income routes share one function.
- **One SQL query for two reports:** the table and date column are passed in as names (`sql.Identifier`), and the service fills the 12 months with the same code for both.
- **Incomes have no category**, so there is no owner rule; a bad `user_id` is a foreign-key error, which gives 400.

## Verified (25 Dec, real database)
- List / filter (`user_id`, `source=salary`, `month=2026-11`) / paging / 404.
- POST with spaces → 201, `source` trimmed, description `null`; unknown user → 400; invalid → 400 with 5 field errors; PUT 200 / 404 / 400; DELETE 204 / 404; PATCH → 405.
- Monthly income for user 1: Oct 75000.00, Nov 87000.00, Dec 75000.00, total 237000.00. This matches the income in the balance report.
- With a test income of 6000, user 2's balance became 58000 − 2849 = 55151.00.
- The expense, report and health endpoints are unchanged; unit tests OK. Data back to 2 / 6 / 18 / 5.
