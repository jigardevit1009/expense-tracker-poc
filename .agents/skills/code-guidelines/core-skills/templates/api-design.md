# API design — Expense POC (`minihttp`, JSON only)

Source: existing routes in `app/routes/` (26 routes) unless marked `proposed — confirm`. Security rules (validation, max page size, IDOR): `security.md`, `security-checklist.md`.

## Paths and methods
- Resource paths are `/api/<plural noun>` and `/api/<plural noun>/{id:int}`; multi-word segments are kebab-case.
  ✅ `/api/expenses/{id:int}`, `/api/reports/monthly-expenses`
  ❌ `/api/expense/{id}`, `/api/reports/monthlyExpenses`
- One `APIGroup` per resource with the prefix set once.
  ✅ `group = APIGroup("/api/expenses")` + `@group.get("/{id:int}")`
- Sub-resources nest under the owner: `GET /api/users/{id:int}/expenses`.
- No PATCH: a missing method gets 405 with an `Allow` header from the router.

## Status codes
| Case | Status | Source |
| --- | --- | --- |
| GET one / list, PUT | 200 | routes |
| POST created | 201 | routes |
| DELETE | 204, empty body | routes |
| invalid body / query / FK to missing row | 400 `ValidationError` | `minihttp/errors.py` |
| no auth (future) | 401 `UnauthorizedError` | `minihttp/errors.py` |
| unknown id or path | 404 `NotFoundError` | `minihttp/errors.py` |
| wrong method | 405 + `Allow` | `minihttp/router.py` |
| duplicate / row in use | 409 `ConflictError` | `base_repository._db_errors` |
| body over limit | 413 | `minihttp/request.py` |
| DB down on `/health` | 503 | `app/routes/health_routes.py` |
| bug | 500 generic body | `minihttp/handler.py` |
- PUT checks the row exists (404) before validating the body.
  ✅ `self.store.find_by_id(expense_id)` first in `update_expense` (`expense_service.py:41`)

## Response shape
- One object: the model's `to_dict()`; money as a decimal string, dates `YYYY-MM-DD`.
  ✅ `"amount": "250.50"`, `"expense_date": "2026-12-01"`
  ❌ `"amount": 250.5`
- Lists: `page_response(...)` from `app/routes/helpers.py` → `{"data", "count", "page", "pages", "size", "total"}`.
  ❌ returning a bare JSON array

## Errors (this file owns the error body)
- Body: `{"error": <error_code>, "message": <text>, "details": {<field>: <problem>}}`, `details` only when present (`AppError.to_dict`).
  ✅ `{"error": "validation_error", "message": "Invalid expense data", "details": {"amount": "must be greater than 0"}}`
  ❌ `Response(400, {"msg": "bad"})` built in a route

## Pagination, filters, sort
- Paging: `page` (default 1) and `size` (default 20, max 100) via `read_paging(request)`.
- Filters are optional query params with the column name: `user_id`, `category_id`, `month=YYYY-MM`, `min_amount`, `source`, `search`.
- Sort is fixed per resource in the repository (expenses: `expense_date DESC, id DESC`); no client sort parameter.

## Versioning and deprecation — proposed — confirm
- Today: no version prefix. A breaking change adds `/api/v2/<resource>` and keeps the old path working.
- A deprecated endpoint sends `Deprecation` and `Sunset` headers (RFC 8594) via `Response(..., headers={...})`.

## Breaking vs non-breaking (Postman collection `postman/` is the client contract)
- Breaking: remove / rename an endpoint, field or enum value · change a field's type, format or meaning · make an optional input required or reject values that were accepted · change a status code, error body, pagination default or sort order.
- Non-breaking: new endpoint · new optional request field · new response field · looser validation.

## Contract
- No OpenAPI file. The Postman collection `postman/Expense-POC.postman_collection.json` documents the requests; update it when a route changes.

## Rule IDs
| ID | Check | Sev |
| --- | --- | --- |
| API-1 | Path naming follows the recorded style | P4 |
| API-2 | Method semantics + status codes match the table above | P3 |
| API-3 | Response shape + date / money format match | P3 |
| API-4 | Error body uses `AppError` / `to_dict` format | P3 |
| API-5 | List endpoints use `read_paging` + `page_response` + recorded filters | P3 |
| API-6 | New / changed route sits in the recorded versioning scheme | P3 |
| API-7 | Breaking change without a new version or deprecation | P2 |
| API-8 | Deprecated endpoint sends `Deprecation` + `Sunset` | P4 |
| API-9 | Contract (Postman collection) updated with the change | P3 |
