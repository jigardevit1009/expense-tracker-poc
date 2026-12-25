# Security rules — Expense POC (JSON API, no UI)

## Input validation
- Every request body goes through its validator before the service uses it; the validator collects all field errors and raises one `ValidationError` (400).
  ✅ `ExpenseValidator.validate(data)` → `raise ValidationError("Invalid expense data", errors)` (`expense_validator.py:42-43`)
  ❌ `Expense.from_dict(request.json())` with no validator call
- The body must be a JSON object; check `isinstance(data, dict)` first.
  ✅ `if not isinstance(data, dict): raise ValidationError("Request body must be a JSON object")` (`expense_service.py:54-55`)
- Query parameters are read with `Request.get_int(name, minimum=, maximum=)` or a helper in `app/routes/helpers.py`, never `int(request.query[...])`.
  ✅ `request.get_int("size", default=DEFAULT_PAGE_SIZE, minimum=1, maximum=MAX_PAGE_SIZE)` (`helpers.py:15`)
  ❌ `size = int(request.query["size"])` (crashes with 500 on `?size=abc`)
- Text fields have a max length taken from `app/validators/rules.py` or the validator's `MAX_*` constant, matching the `VARCHAR` size in `schema.sql`.
  ✅ `len(description) > MAX_DESCRIPTION` (`expense_validator.py:39`)
- Ids from the URL win over ids in the body.
  ✅ `Expense.from_dict({**data, "id": expense_id})` (`expense_service.py:44`)
- Request bodies over `max_body_bytes` (1 MB default in `make_handler`) are rejected with 413; never raise the limit without a reason.

## SQL
- Values only through `%s` parameters; table / column names only through `sql.Identifier`; `sql.SQL` only for fixed developer text. Details: `security-checklist.md › C1`.
  ✅ `sql.SQL("SELECT * FROM {} WHERE id = %s").format(sql.Identifier(self.table))` + `(entity_id,)` (`base_repository.py:80-82`)
  ❌ `cur.execute(f"SELECT * FROM {table} WHERE id = {entity_id}")`
- `ILIKE` search values escape `%` and `_` before adding the wildcards (`security-checklist.md › C1`).
  ✅ `pattern = "%" + text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"`
  ❌ `pattern = f"%{search}%"` (`user_repository.py:27`, pre-existing)

## Secrets and config
- Secrets live only in `.env` (git-ignored); `.env.example` lists the keys without values.
- Read config through `app/config/settings.py` (`settings.db_password`), never print or log it; `repr(settings)` masks it.
  ❌ `logger.info("DB password %s", settings.db_password)`
- Never commit `.env`; check with `git ls-files .env` → empty output.

## Errors
- Clients never see stack traces, SQL or file paths: `minihttp/handler.py` logs unexpected exceptions and sends `{"error": "internal_error", "message": "Something went wrong"}` (`error-handling.md`).

## Authentication and authorization
- The POC has NO authentication ("Auth is out of scope at first", `documentation/00-project-plan.md:13`); `user_id` comes from the request. Any new endpoint keeps the owner checks that exist.
  ✅ `_check_category_owner` → 400 when the category belongs to another user (`expense_service.py:58-67`)
- Adding auth later: `UnauthorizedError` (401) exists in `minihttp/errors.py`; every endpoint except `/health` then checks it, and every `{id}` lookup checks ownership (`security-checklist.md › B`).

## Dependency audit
- Command: TODO: confirm (no audit tool installed; `pip-audit` was declined on 25 Dec 2026).
- Runtime dependencies stay `psycopg[binary]` and `psycopg_pool` only.

## OWASP Top 10 map
| OWASP | Where it is handled |
| --- | --- |
| A01 Broken access control | owner rules in services; no auth yet (above) |
| A03 Injection | `%s` + `sql.Identifier` in `app/database/repositories/` |
| A04 Insecure design | validators + 400 / 409 rules |
| A05 Security misconfiguration | `.env` git-ignored, generic 500 body |
| A06 Vulnerable components | audit: TODO: confirm |
| A09 Logging failures | `app/utils/logger.py`, never-log list in `error-handling.md` |

Run the full checklist on every change: `security-checklist.md`.
