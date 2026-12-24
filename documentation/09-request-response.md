# Step 9: `Request` and `Response` classes

**Phase 3, HTTP API.** Files: `app/core/request.py`, `app/core/response.py`, `app/core/errors.py` (`PayloadTooLargeError`), `app/main.py` (`HelloHandler` uses them).

## Why
In Step 8 every handler method repeated low-level work: reading `Content-Length`, decoding bytes, `json.loads`, and the 4 response steps. Bad JSON crashed the request. Step 9 wraps that work in two small classes, the same idea as Express's `req` and `res`, and adds the first **central error handler**.

| Express | This project (`app/core/`) |
|---|---|
| `req.method`, `req.path` | `request.method`, `request.path` (without the query) |
| `req.query.page` | `request.query["page"]` (always a string) |
| `req.body` (from `express.json()`) | `request.json()`, and bad JSON raises a 400 |
| `res.status(201).json(data)` | `return Response(201, data)` |
| Error middleware `(err, req, res, next)` | `except AppError as e` in `_handle` |

## `Request` (`app/core/request.py`)
- `urlsplit(raw_path)` splits `/api/expenses?page=2` into `.path` (`/api/expenses`) and `.query` (`page=2`).
- `parse_qs("page=2&tag=a&tag=b")` gives `{"page": ["2"], "tag": ["a", "b"]}`. Every value is a list, because a key can appear more than once. We keep `values[0]`, so handlers write `request.query["page"]` instead of `request.query["page"][0]`. The cost is that repeated keys keep only their first value.
- `from_handler(handler, max_body_bytes=1_000_000)` is a `@classmethod` alternative constructor, the same pattern as `Expense.from_dict`. It:
  1. reads `Content-Length` (a non-number gives **400**),
  2. raises **413** `PayloadTooLargeError` if it is over the limit, **before** reading the body,
  3. reads exactly `length` bytes from `rfile`.
- `json()` is a method, not an attribute, so the body is parsed only when a handler needs it. An empty body gives **400** "Request body is empty". Invalid JSON or invalid UTF-8 gives **400** "Request body is not valid JSON".

## `Response` (`app/core/response.py`)
- `Response(status=200, body=None, headers=None)`. `headers or {}` avoids a mutable default argument (see Step 3).
- `to_bytes()` uses `json.dumps(body, ensure_ascii=False, default=str)`:
  - `default=str` converts types JSON doesn't know: `Decimal("250.50")` becomes `"250.50"`, and `date(2026, 12, 21)` becomes `"2026-12-21"`.
  - `ensure_ascii=False` sends `₹` as a real character, not `\u20b9`.
- `send(handler)` performs the 4 response steps from Step 8 in one place: status, headers (`Content-Length` counted in **bytes**: `"₹ chai"` is 6 characters but 8 bytes), `end_headers()`, then `wfile.write`.

## Central error handler (`HelloHandler._handle` in `app/main.py`)
```python
def _handle(self):
    try:
        request = Request.from_handler(self)
        response = self._dispatch(request)
    except AppError as e:
        response = Response(e.status_code, e.to_dict())
    response.send(self)
```
How bad JSON becomes a 400:
`request.json()` → `json.loads` raises `JSONDecodeError` → caught and re-raised as `ValidationError` → passes up through `_dispatch` (no try/except needed there) → `except AppError` in `_handle` catches it (a `ValidationError` *is an* `AppError`) → `Response(400, {...}).send(self)`.

Endpoints raise errors and **one place** turns them into HTTP responses. `_dispatch` is a temporary stand-in; the Router replaces it in Step 10.

## Design decisions
| Decision | Reason |
|---|---|
| Classes live in `app/core/`, with only relative imports (`from .errors import ...`) | `core/` is the reusable mini framework. It moves out of `app/` after the POC, and an `app.core...` import would break then. |
| `max_body_bytes` is a **parameter**, not a module constant | Config is passed in, so each app chooses its own limit. |
| Check the size **before** `rfile.read` | After the read, a 2 GB body would already be in memory. |
| Small `try` block (only around `int(...)`) | It makes clear which line the `except` protects. |
| Turn `JSONDecodeError` into `ValidationError` | The client gets a clean 400 with a clear message, not a crash. |

## Try it (Postman, server running with `python -m app.main`)
| Request | Result |
|---|---|
| `GET /api/expenses?page=2&sort=amount` | 200 `{"path": "/api/expenses", "query": {"page": "2", "sort": "amount"}}` |
| `POST /api/expenses` with `{"amount": "250.50"}` | 201 `{"received": {"amount": "250.50"}}` |
| `POST` with `{"amount": }` | 400 `{"error": "validation_error", "message": "Request body is not valid JSON"}` |
| `POST` with an empty body | 400 `"Request body is empty"` |
| `POST` with a body over the limit | 413 `{"error": "payload_too_large", ...}` |

## Common mistakes (from this step)
| Mistake | Problem | Fix |
|---|---|---|
| `from app.core.errors import ...` inside `core/` | Breaks when `core/` moves out of `app/` | `from .errors import ...` |
| `max_body_bytes = 1_000_000` as a module-level global | The caller can't change the limit | `def from_handler(cls, handler, max_body_bytes=1_000_000)` |
| Size check inside the `try` that guards `int(...)` | Works, but hides which line the `try` protects | Keep the `try` around `int(...)` only |
| `Content-Length` as `len(text)` | Wrong for `₹` and other multi-byte characters | `len(payload)` on the encoded **bytes** |
