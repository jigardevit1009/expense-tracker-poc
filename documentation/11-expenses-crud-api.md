# Step 11: Expenses CRUD over HTTP (the first real API)

**Phase 3, HTTP API.** Files: `app/services/expense_service.py`, `app/routes/expense_routes.py`, `app/main.py` (`router.include(expense_routes.group)`), `app/core/handler.py` (`do_PATCH`).
Storage is still the JSON file (`FileExpenseStore`). PostgreSQL replaces it in Phase 4.

## The layers
```
Postman → Router → expense_routes.py   HTTP only: read the request, choose the status code, build a Response
                 → ExpenseService      rules: validate, build the Expense (knows nothing about HTTP)
                 → FileExpenseStore    storage (replaced by an ExpenseRepository on PostgreSQL)
```
| Express project | This project |
|---|---|
| `routes/expenses.js` + controller `(req, res) => ...` | `app/routes/expense_routes.py` (each decorated function is the controller) |
| `services/expenseService.js` | `app/services/expense_service.py` |
| Model + DB access | `FileExpenseStore` now, `ExpenseRepository` in Phase 4 |

There is no separate `controllers/` file yet: the route functions are 2–3 lines each, so a controller file would only forward calls.

## Endpoints
| Method | Path | Success | Errors |
|---|---|---|---|
| GET | `/api/expenses` | 200 `{"data": [...], "count": N}` | — |
| GET | `/api/expenses/{id}` | 200 expense | 404 |
| POST | `/api/expenses` | 201 expense with the new `id` | 400 (bad fields, with `details`; body not a JSON object; bad JSON; empty body) |
| PUT | `/api/expenses/{id}` | 200 updated expense | 400, 404 |
| DELETE | `/api/expenses/{id}` | 204, empty body | 404 |
| any other method | `/api/expenses/{id}` | — | 405 with `Allow: GET, PUT, DELETE` |

Example body:
```json
{"user_id": 1, "category_id": 2, "amount": "250.50", "expense_date": "2026-12-20", "description": "Lunch"}
```

## Key ideas
- **Dependency injection:** `ExpenseService(store)` receives its storage. Switching to PostgreSQL changes one line in `expense_routes.py`: `ExpenseService(ExpenseRepository(pool))`. Routes, service, models, validators and `core/` stay the same. (Like Spring constructor injection.)
- **No `try`/`except` in routes:** `NotFoundError` and `ValidationError` travel up to the central handler (Step 10), which turns them into 404/400. Route functions contain only the normal case.
- **`{**data, "id": expense_id}`** is a dict spread, like JS `{...data, id: expenseId}`. It builds a new dict, and the id always comes from the **URL**. A body with `"id": 5` sent to `PUT /api/expenses/1` cannot overwrite expense 5.
- **`isinstance(data, dict)`:** valid JSON can be a list or a number. Without the check, `data.get(...)` would crash (`AttributeError` → 500). With it, the client gets a 400.
- **`{"data": [...], "count": N}`** instead of a bare list leaves room for `page` and `total` (Step 12) without breaking clients.
- **`do_PATCH` in the handler:** `http.server` answers unknown methods itself with a 501 HTML page. With `do_PATCH`, the request reaches the router, which returns a JSON 405.

## Known limitation (why PostgreSQL matters)
`ThreadingHTTPServer` handles requests in parallel. Two simultaneous POSTs can both read the file, both compute `max(id) + 1`, and both save the same id. A JSON file has no protection against that; PostgreSQL `SERIAL` ids and transactions solve it.

## Common mistakes (from this step)
| Mistake | Problem | Fix |
|---|---|---|
| Reading the id from the body in PUT | The client can overwrite another record | `{**data, "id": expense_id}`: the URL wins |
| Reading `{**data}` as "positional arguments" | In a dict literal, `**` copies keys (spread); in a call, it passes keyword arguments | — |
| No `do_PATCH` (or another method) in the handler | `http.server` returns a 501 HTML page, not our JSON | Add `do_PATCH` → `self._handle()` |
| Thinking models change with the database | Models describe data, not storage | Only the store/repository changes |
