# Error handling — Expense POC

Source: `minihttp/errors.py`, `minihttp/handler.py`, `app/utils/logger.py`. HTTP error body: `api-design.md › Errors` (API-4). Stack-trace / SQL leaks: `security-checklist.md › B`.

## Error types
| Class | Status | Use for |
| --- | --- | --- |
| `ValidationError` | 400 | bad body / query, FK to a missing row |
| `UnauthorizedError` | 401 | no / bad credentials (future auth) |
| `NotFoundError` | 404 | unknown id |
| `MethodNotAllowedError` | 405 | raised by the router only |
| `ConflictError` | 409 | duplicate, row still in use |
| `PayloadTooLargeError` | 413 | raised by `Request` only |

## Throwing
- Raise an `AppError` subclass with a client-safe message; field problems go in `details`.
  ✅ `raise ValidationError("Invalid expense data", {"category_id": "does not exist"})` (`expense_service.py:64`)
  ❌ `raise Exception("bad category")`, `return {"error": ...}` from a service
- Translate low-level errors at the layer that knows them; never let `psycopg` errors reach a route.
  ✅ `except errors.UniqueViolation as e: raise ConflictError(message)` (`base_repository.py:51-53`)
- Translate a lookup error only when its meaning changes.
  ✅ category id in the BODY not found → `ValidationError` 400, not 404 (`expense_service.py:62-64`)

## Central handler
- `minihttp/handler.py` `_handle` is the only place that turns errors into responses: `AppError` → its status + `to_dict()`; any other exception → `logger.exception(...)` + generic 500.
  ❌ `try: ... except NotFoundError: return Response(404, ...)` inside a route function
- Transactions roll back before the error is translated: `with self._db_errors(), get_transaction() as cur:` (`base_repository.py:95`).

## Swallowed errors
- Never `except Exception: pass`; catch the narrowest type and re-raise or translate.
  ✅ `except Exception: conn.rollback(); logger.warning(...); raise` (`connection.py:75-78`)
  ❌ `except Exception: return None`
- Threads: `ThreadingHTTPServer` runs each request in a thread; any exception must end in `_handle` (no bare `threading.Thread` in request code).

## Logging
- Every module: `logger = logging.getLogger(__name__)`; `setup_logging(settings.log_level)` runs once in `app/main.py`; output goes to the console and `logs/app.log`.
- Levels: `exception` for bugs (with traceback) · `warning` for rollbacks and handled failures · `info` for requests and timing · `debug` for local detail.
- Use `%s` arguments, not f-strings, in log calls.
  ✅ `logger.exception("Unhandled error on %s %s", self.command, self.path)` (`handler.py:48`)
  ❌ `logger.info(f"user {user}")`

## Never log
- `settings.db_password`, the `.env` contents, full request bodies, email addresses in bulk, database connection strings.
  ✅ `repr(settings)` (masked)
  ❌ `logger.debug("conn info %s", connection_info())`

## Rule IDs
| ID | Check | Sev |
| --- | --- | --- |
| ERR-1 | Swallowed error (empty `except`, or logged and dropped) | P2 |
| ERR-2 | Unhandled thread / async error outside `_handle` | P2 |
| ERR-3 | Secret or PII in a log call (never-log list) | P2 |
| ERR-4 | Raises an `AppError` subclass, not `Exception` / a string | P3 |
| ERR-5 | Errors reach the central handler; no error → response mapping in a route | P3 |
| ERR-6 | Expected errors → 4xx with message; unexpected → generic 500 | P3 |
| ERR-7 | Module logger via `logging.getLogger(__name__)` with `%s` args | P4 |
