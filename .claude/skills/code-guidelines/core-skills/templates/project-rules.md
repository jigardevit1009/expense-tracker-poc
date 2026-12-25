# Project rules — Expense POC

Naming and import order: `python-standards.md › Naming`, `› Imports`.

## Folder map (where new code goes)
| Path | Holds |
| --- | --- |
| `minihttp/` | the reusable framework: `request.py`, `response.py`, `router.py`, `handler.py`, `errors.py` |
| `app/main.py` | entry point (`python -m app.main`): `build_router()`, pool open/close, server |
| `app/config/settings.py` | `.env` loader + `Settings` |
| `app/routes/<resource>_routes.py` | one `APIGroup` per resource; `helpers.py` = paging / query helpers |
| `app/services/<resource>_service.py` | business rules |
| `app/models/<resource>.py` | data classes |
| `app/validators/<resource>_validator.py` | input checks; `rules.py` = shared checks |
| `app/database/repositories/<resource>_repository.py` | SQL, one class per table |
| `app/database/schema.sql`, `seed.sql` | schema (re-runnable, drops tables) and demo data |
| `app/utils/` | `logger.py`, `decorators.py`, `dates.py` |
| `tests/unit/`, `tests/integration/` | tests (`testing.md`) |
| `examples/` | other apps built on `minihttp` |
| `documentation/` | step guides + demo plan · `docs/` = feature docs + review reports |

## New API resource (7 steps)
1. table in `schema.sql` → 2. model → 3. validator → 4. repository (`BaseRepository`) → 5. service → 6. `<resource>_routes.py` (`APIGroup`) → 7. one `router.include(...)` line in `app/main.py`.

## Banned patterns
| ❌ Banned | ✅ Use |
| --- | --- |
| `f"... WHERE email = '{email}'"` (`sql_injection_demo.find_user_unsafe`, demo only) | `"... WHERE email = %s"` + `(email,)` |
| `float` for money | `Decimal` / `Money` |
| Flask, FastAPI, Django or any web framework | `minihttp` |
| a new runtime package in `requirements.txt` | ask first; dev tools go in `requirements-dev.txt` |
| `print(...)` in `app/` or `minihttp/` | `logger = logging.getLogger(__name__)` |
| reading `os.environ` outside `app/config/settings.py` | `from app.config.settings import settings` |
| printing `settings.db_password` | the masked `repr(settings)` |
| a route importing another route module | build the service in the route module (`user_routes.py:14`) |
| Node.js code or folders | Python only |

## Header comment
- When: creating, enhancing or updating functionality (bug fixes too). Not for refactor / formatting / typo / lint-only / comment-only changes, tests, config, `schema.sql` / `seed.sql`.
- Where: the docstring of each public class, route function, service class and public module-level function. No header on `_private` helpers. The docstring exists already → add the tags inside it, never a second docstring.
- Author: run `git config user.name` before every code change. Empty → stop and ask.
- Tags, in this order, dates `YYYY-MM-DD`: `@author` · `@maintainer` · `@since` · `@updated` · `@description`.

| Case | @author | @maintainer | @since | @updated | @description |
| --- | --- | --- | --- | --- | --- |
| New functionality | git user | git user | today | today | what it does |
| Update, header exists | keep | git user | keep | today | update only if behaviour changed |
| Update, @author blank | keep blank | git user | keep | today | update only if behaviour changed |
| Update, no header yet | blank | git user | blank | today | what it does now |

✅
```python
class IncomeService:
    """Income use cases: list, get, create, update, delete.

    @author <git user.name>
    @maintainer <git user.name>
    @since 2026-12-25
    @updated 2026-12-25
    @description Validates incomes and saves them through the injected store.
    """
```
❌ overwriting an existing `@author` or `@since`, or filling a blank `@author`.
