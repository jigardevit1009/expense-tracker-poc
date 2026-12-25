# Step 17: Users API

The first resource built entirely on the pieces from Steps 1–16. Only one repository class (~20 lines), one service and one routes file are new.

## Files
| File | Change |
|---|---|
| `app/models/user.py` | `User.from_row(row)` |
| `app/validators/user_validator.py` | the email is checked after `.strip()` |
| `app/database/repositories/base_repository.py` | `unique_messages`, `_db_errors()`, `_find_page()` |
| `app/database/repositories/expense_repository.py` | `find_page` ends with `self._find_page(...)` |
| `app/database/repositories/user_repository.py` | new: table, columns, `unique_messages`, search |
| `app/services/user_service.py` | new: `_clean()` validates, trims and lowercases the email |
| `app/routes/user_routes.py` | new: CRUD + `GET /api/users/{id}/expenses` |
| `app/main.py` | `router.include(user_routes.group)` |

## Endpoints
| Method | Path | Result |
|---|---|---|
| GET | `/api/users?search=&page=&size=` | 200, paged list (search matches name or email, case-insensitive) |
| GET | `/api/users/{id}` | 200 or 404 |
| GET | `/api/users/{id}/expenses?page=&size=` | 200 paged expenses, newest first; 404 if the user does not exist |
| POST | `/api/users` | 201; 400 for invalid data; **409** "Email is already in use" |
| PUT | `/api/users/{id}` | 200; 400; 404; 409 |
| DELETE | `/api/users/{id}` | 204 or 404 (`ON DELETE CASCADE` also removes the user's categories, expenses and incomes) |

## Key ideas
- **One error translator:** `_db_errors()` is a `@contextmanager` that wraps every write. Database errors leave as app errors:

  | Database error | App error | HTTP |
  |---|---|---|
  | `ForeignKeyViolation` | `ValidationError` | 400 |
  | `UniqueViolation` | `ConflictError` | 409 |

  The 409 message is looked up by `e.diag.constraint_name` in the subclass's `unique_messages`.
- **Order of `with self._db_errors(), get_transaction() as cur:`** — the inner context (`get_transaction`) exits first, so the transaction rolls back before the outer context translates the error.
- **Shared paging:** each repository builds `conditions` and `params`, and `_find_page()` runs `COUNT(*)` + `LIMIT/OFFSET`. Values go in as `%s`, the table name as `sql.Identifier`, and only our own fixed text as `sql.SQL`.
- **Normalisation is business logic** (service layer): trimming and lowercasing make `RAVI@example.com` a duplicate of `ravi@example.com`, because PostgreSQL's `UNIQUE` is case-sensitive.
- **Brackets around `OR`:** `(name ILIKE %s OR email ILIKE %s)` stays correct when more `AND` filters are added.
- **Reuse across resources:** `/api/users/{id}/expenses` calls `service.get_user()` (404 for free) and then the existing `ExpenseService.list_expenses(user_id=...)`. There is no new SQL.

## Verified (25 Dec, real database)
- Create with spaces and mixed case → 201, saved as `"Neha Joshi"` / `"neha@example.com"`; duplicate and `RAVI@example.com` → 409; invalid → 400.
- `/api/users/2/expenses` → [18, 17, 16]; `?size=2&page=2` → [16]; `/api/users/1/expenses?size=3` → [15, 14, 13], total 15; `/api/users/99/expenses` → 404; `page=0` → 400.
- Expenses API unchanged after the refactor (`?user_id=1&min_amount=10000` → [11, 6, 1]); unit tests 10 OK. Data back to 2 users / 18 expenses.
