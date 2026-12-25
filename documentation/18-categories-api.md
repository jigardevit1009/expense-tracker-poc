# Step 18: Categories API

## Files
| File | Change |
|---|---|
| `app/models/category.py` | new: `Category(user_id, name, description=None, id=None)` |
| `app/validators/category_validator.py` | new: `user_id` positive int, `name` 1–50, `description` optional string up to 255 |
| `app/database/repositories/category_repository.py` | new: `unique_messages` for `uq_category_user_name`, `find_page(user_id=...)` |
| `app/services/category_service.py` | new: `_clean` trims the name; a blank description becomes `None` (NULL) |
| `app/routes/category_routes.py` | new: CRUD under `/api/categories` |
| `app/database/repositories/base_repository.py` | `_db_errors(deleting=False)`; `delete` passes `deleting=True` |
| `app/services/expense_service.py` | `ExpenseService(store, category_store)` + `_check_category_owner` |
| `app/routes/expense_routes.py`, `app/main.py` | wiring |

## Endpoints
| Method | Path | Result |
|---|---|---|
| GET | `/api/categories?user_id=&page=&size=` | 200, sorted by owner, then name |
| GET | `/api/categories/{id}` | 200 or 404 |
| POST | `/api/categories` | 201; 400 invalid data or unknown user; **409** duplicate name for the same user |
| PUT | `/api/categories/{id}` | 200; 400 (also `{"user_id": "cannot be changed"}`); 404 (checked first); 409 |
| DELETE | `/api/categories/{id}` | 204; 404; **409** "Category is in use and cannot be deleted" |

## Key ideas
- **One database error, two meanings.** `ForeignKeyViolation` on INSERT/UPDATE means the row points to something missing (400). On DELETE it means other rows still point here (409, from `ON DELETE RESTRICT`). The default parameter `deleting=False` lets `delete` choose the second meaning without changing the other callers.
- **Uniqueness per user.** `UNIQUE (user_id, name)` allows Ravi's "Food" and Asha's "Food" to both exist. A second "Food" for the same user → 409.
- **Business rule in the service:** an expense's category must belong to the same user. The database cannot check this with a simple FK, so `ExpenseService` reads the category through an injected second repository and returns 400 with `{"category_id": "does not belong to this user"}`. An unknown `category_id` in the body is also 400 (input error), not 404.
- **A category cannot change owner (code-review fix, 25 Dec).** Moving category 1 from Ravi to Asha would leave Ravi's expenses pointing at Asha's category and break the owner rule for existing data. `update_category` loads the existing row first (404 if missing) and returns 400 if `user_id` differs. `update_expense` also checks that the expense exists first, so `PUT /api/expenses/99` is 404 whatever the body contains.
- **`(value or "").strip() or None`**: missing, empty or blank becomes `None`, stored as NULL.

## Verified (25 Dec, real database)
List / filter / 404; POST 201 with trimmed name and NULL description; duplicate → 409; the same name for another user → 201; unknown user → 400; PUT duplicate → 409; DELETE a category in use → 409; DELETE → 204. Ownership rule: user 2 + category 1 → 400, + category 5 → 201, category 99 → 400; PUT to another user's category → 400. The Expenses and Users endpoints are unchanged; unit tests OK. Data back to 2 / 6 / 18 / 5.
