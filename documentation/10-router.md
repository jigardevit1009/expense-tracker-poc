# Step 10: The Router (how Express routing works under the hood)

**Phase 3, HTTP API.** Files: `app/core/router.py`, `app/core/handler.py`, `app/core/errors.py` (`MethodNotAllowedError`, `headers`), `app/routes/hello_routes.py` (test routes), `app/main.py` (`build_router`).

## Why
Step 9 still had one hard-coded `_dispatch` method with an `if` per path. A real API needs: many endpoints in separate files, path parameters (`/api/expenses/5`), and automatic 404/405. The Router does this, and it lives in `core/`, so it knows nothing about expenses and can be reused by any API.

| Express | This project |
|---|---|
| `const r = express.Router()` + `app.use("/api/expenses", r)` | `group = APIGroup("/api/expenses")` + `router.include(group)` |
| `r.get("/:id", fn)` | `@group.get("/{id:int}")` above `def fn(request):` |
| `req.params.id` (always a string) | `request.path_params["id"]` (already an `int` with `:int`) |
| Automatic 404 | `NotFoundError` → 404 |
| No automatic 405 | Wrong method on a known path → 405 + `Allow: GET, POST` header |
| Error middleware | `except AppError` → 4xx JSON; `except Exception` → logged traceback + generic 500 |

## How a request flows
```
http.server → Handler._handle (core/handler.py)
   → Request.from_handler        (core/request.py; 400/413)
   → router.resolve(request)     (core/router.py; 404/405, fills path_params)
   → route function(request)     (app/routes/*.py; returns a Response)
   → response.send(self)         (core/response.py)
```

## Path → regex
Each route path is compiled **once, at startup**:

| Route path | Regex | Converters |
|---|---|---|
| `/api/hello` | `^/api/hello$` | none |
| `/api/hello/{name}` | `^/api/hello/(?P<name>[^/]+)$` | none (string) |
| `/api/hello/double/{n:int}` | `^/api/hello/double/(?P<n>\d+)$` | `{"n": int}` |

- `PARAM_PATTERN = r"\{(\w+)(?::(int))?\}"` finds `{name}` / `{name:int}`. `PARAM_PATTERN.sub(replace, path)` swaps each one for a named group, like JS `path.replace(regex, fn)`.
- `(?P<id>...)` is a **named group**; `match.groupdict()` returns `{"id": "5"}`.
- `\d+` means digits only (`/double/abc` → 404). `[^/]+` means one path segment only.
- `^...$` means the whole path must match.
- A trailing slash is ignored: `/api/hello/` equals `/api/hello`.

## `resolve()`: matching rules
1. Try routes **in registration order**. The first route where the path **and** the method match wins.
2. Path matches but the method doesn't: remember the method in `allowed`.
3. Nothing matched: if `allowed` is not empty, **405** with `Allow`; otherwise **404**.

**Order matters:** `"/{name}"` registered before `"/boom"` means `/boom` goes to the `{name}` route. Put fixed paths before `{param}` paths.

## Decorator with arguments: `@group.get("/{id}")`
1. `group.get("/{id}")` runs first and **returns** the inner `decorator`.
2. `decorator(func)` runs next. It **records** `(method, path, func)` in `group.routes` and returns `func` **unchanged** (no wrapper, unlike `@log_execution_time`).
3. `func` itself only runs later, once per matching request.

Steps 1–2 happen when the routes file is **imported** (at startup). That's why `from app.routes import hello_routes` in `main.py` is enough to register every route.

## `make_handler(router, max_body_bytes)`: a class built inside a function
`http.server` wants a **class**, not an object. `make_handler` defines `Handler` inside a function, so the class remembers `router` and `max_body_bytes` (a **closure**). This passes config in without global variables, which keeps `core/` reusable.

## Error handling order
```python
except AppError as e:      # expected: 400/404/405/413 → clean JSON
    ...
except Exception:          # a bug: full traceback in logs/app.log, client gets a generic 500
    ...
```
`AppError` is a subclass of `Exception`, and Python uses the **first matching** `except`. If `Exception` came first, every 404/400 would become a 500. Specific first, general last (as with Java `catch` blocks).
The 500 response never includes the stack trace: internal details stay in the log (security).

## Try it (`python -m app.main`)
| Request | Result |
|---|---|
| `GET /api/hello?x=1` | 200 `{"message": "Hello", "query": {"x": "1"}}` |
| `GET /api/hello/Jigar` | 200 `{"message": "Hello Jigar"}` |
| `GET /api/hello/double/21` | 200 `{"n": 21, "double": 42}` (a number) |
| `GET /api/hello/add/2/3` | 200 `{"a": 2, "b": 3, "sum": 5}` |
| `GET /api/hello/double/abc` | 404 |
| `DELETE /api/hello` | 405, `"allowed": ["GET", "POST"]`, header `Allow: GET, POST` |
| A route with a bug | 500 "Something went wrong" + traceback in `logs/app.log` |

## Common mistakes (from this step)
| Mistake | Problem | Fix |
|---|---|---|
| `request.path_params["a","b"]` | `"a","b"` is a **tuple**, so it looks up the single key `("a", "b")` → `KeyError` → 500 | One key per lookup: `params["a"]`, `params["b"]` |
| Registering `"/{name}"` before `"/boom"` | `/boom` is captured as `name="boom"` | Fixed paths first |
| Thinking the decorated function runs at startup | It only runs per request; the decorator just registers it | — |
| `except Exception` before `except AppError` | Every expected error becomes a 500 | Specific `except` first |
