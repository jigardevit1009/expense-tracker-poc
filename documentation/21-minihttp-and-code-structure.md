# Step 21: `minihttp/` as its own package, and a comments and structure pass

## 1. `app/core/` → `minihttp/`
Decided on 22 Dec (option A) and done on 25 Dec, once all the API code was finished.

```
expense-management-poc/
├── minihttp/        ← the reusable mini framework (was app/core/)
│   ├── __init__.py  ← re-exports: from minihttp import Router, Response, make_handler, ...
│   ├── errors.py    request.py    response.py    router.py    handler.py
└── app/             ← the Expense & Finance API, built on minihttp
```

**How it was done:**
1. `git mv app/core minihttp` (the file history is kept).
2. Every `from app.core.X import ...` in `app/` became `from minihttp.X import ...` (19 files).
3. Nothing inside the framework changed except comments, because it already used only relative imports (`from .errors import ...`). That was the reason for the "relative imports only inside `core/`" rule from Step 9.
4. Checked: `minihttp/` imports nothing from `app/`, and importing `minihttp` does not load `app`.

**Why it matters:** the framework is now clearly a separate library. Another project (for example the Books API in the demo) can copy the `minihttp/` folder and use it with zero changes. A later upgrade would add a `pyproject.toml` so it can be installed with `pip install -e`.

## 2. Comments and structure
| Change | Where |
|---|---|
| Every module starts with a docstring saying what it is for | all files |
| Every class and function has a docstring (what it does, what it returns, which errors) | all files |
| Imports grouped: standard library → third-party (`psycopg`) → `minihttp` → `app` | all files |
| **`app/routes/helpers.py`** (new): `read_paging`, `page_response`, `required_user_id`, `query_date`. The list response was built 5 times before. | routes |
| **`app/validators/rules.py`** (new): `is_positive_int`, `parse_amount`, `parse_date`, `MAX_AMOUNT`, `MAX_DESCRIPTION`. The income validator no longer calls the expense validator's private helpers. | validators |
| `user_routes.py` builds its own `ExpenseService` instead of importing another route file (avoids circular imports) | routes |
| `ExpenseRepository` uses the shared `month_range()` | repositories |
| `main.py` passes `settings.log_level` to `setup_logging()` (`LOG_LEVEL` in `.env` now works) | main |

**No behaviour changed.** Every error message and status code is the same.

## 3. Verified (25 Dec)
- `python -m compileall app minihttp`: OK. Unit tests: OK.
- A 47-check regression test over every endpoint (success and error cases, the 405 `Allow` header, report totals 68659.00 / 21809.75 / 237000.00 / 168341.00): **all pass**. Data back to 2 / 6 / 18 / 5.
- `python -m app.main` starts and `/health` → 200; `sql_injection_demo` and `transaction_demo` work as before.

**Note:** the step guides 03–12 still say `app/core/...`. They describe the code as it was at that step; today the same files are in `minihttp/`.
