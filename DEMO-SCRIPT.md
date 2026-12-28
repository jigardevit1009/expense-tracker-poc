# Expense Manager POC: demo script (60 minutes)

A step-by-step plan for the live demo: what to show, what to say, and the exact JSON to send.
All responses below are real outputs from the app, on a freshly reset database.

## 0. Before the demo (15 minutes earlier)

1. In pgAdmin, open database `expense_db` and run `app/database/schema.sql`, then `app/database/seed.sql`.
   This resets the data, so the ids and totals below match exactly.
2. Start the server in a terminal at the project root:
   ```bat
   .venv\Scripts\activate.bat
   python -m app.main
   ```
   You should see `Expense Manager v0.1.0 listening on http://127.0.0.1:8000`.
3. Open your API client (Postman or Thunder Client) and set the header `Content-Type: application/json` for POST and PUT.
4. Open VS Code with these files in tabs: `README.md`, `app/main.py`, `minihttp/router.py`, `minihttp/handler.py`,
   `app/routes/expense_routes.py`, `app/services/expense_service.py`, `app/validators/expense_validator.py`,
   `app/database/repositories/base_repository.py`, `app/database/schema.sql`, `logs/app.log`.

### Demo data after the reset

| Table | Rows | Key ids |
| --- | --- | --- |
| users | 2 | 1 = Ravi Shah, 2 = Asha Mehta |
| categories | 6 | Ravi: 1 Food, 2 Rent, 3 Transport, 4 Shopping · Asha: 5 Food, 6 Bills |
| expenses | 18 | Ravi Oct–Dec 2026 (15 rows), Asha Dec 2026 (3 rows) |
| incomes | 5 | Ravi: 3 salaries + 1 freelance · Asha: 1 salary |

New rows you create in the demo get these ids: user **3**, category **7**, expense **19**, income **6**.

## 1. Introduction (5 min)

Say:
- "This is an Expense Manager REST API: users, categories, expenses, incomes and reports."
- "It is written in plain Python with **no web framework**. I built a mini framework, `minihttp`, on top of
  Python's built-in `http.server`, so we can see what frameworks like Express or Flask do inside."
- "Data is stored in PostgreSQL using `psycopg` 3. Those are the only two outside libraries (`requirements.txt`)."
- Goal of the POC: learn Python by building something real: classes, decorators, context managers, generators,
  `Decimal` for money, and database access with parameterized SQL.

## 2. Architecture and folders (10 min)

Show `README.md` → Structure table. Say: "Every request goes through the same layers, one job each":

```
http.server → minihttp handler → Router → route (controller) → service → repository → PostgreSQL
```

| Layer | File to show | One sentence to say |
| --- | --- | --- |
| Server | `app/main.py` | Builds the router, opens the DB pool, starts `ThreadingHTTPServer` (one thread per request). |
| Framework | `minihttp/router.py` | Paths like `/api/expenses/{id:int}` become regexes; the first match wins. |
| Error handling | `minihttp/handler.py` | One central place turns errors into JSON; unknown errors are logged, client sees a clean 500. |
| Route | `app/routes/expense_routes.py` | Reads the request, calls the service, returns a `Response`. Like an Express controller. |
| Service | `app/services/expense_service.py` | Business rules, e.g. "the category must belong to the same user". No HTTP, no SQL. |
| Validator | `app/validators/expense_validator.py` | Checks every field and returns **all** errors at once. |
| Repository | `app/database/repositories/base_repository.py` | The only place with SQL. Always `%s` parameters, never string building. |
| Database | `app/database/schema.sql` | 4 tables, foreign keys, `CHECK (amount > 0)`, indexes, `updated_at` trigger. |

Node.js comparison: `minihttp` ≈ Express, route file ≈ Express router + controller, service ≈ service layer,
repository ≈ a model / DAO with `mysql2` placeholders.

## 3. Start the app and health check (3 min)

| Method | URL | Expected |
| --- | --- | --- |
| GET | `http://127.0.0.1:8000/health` | `200` |

```json
{"status": "ok", "app": "Expense Manager", "version": "0.1.0", "database": "up"}
```

Say: "Health is outside `/api` because monitoring tools call it. If PostgreSQL is down it returns `503` and
`database: down`, but the app keeps running."

## 4. Read APIs: lists, filters, paging (8 min)

| # | Method | URL | What to point out |
| --- | --- | --- | --- |
| 4.1 | GET | `/api/users` | List shape: `data, count, page, pages, size, total` |
| 4.2 | GET | `/api/categories?user_id=1` | Filter by owner |
| 4.3 | GET | `/api/expenses?user_id=1&month=2026-12&size=2` | Month filter + paging: `total 5`, `pages 3` |
| 4.4 | GET | `/api/expenses?user_id=1&min_amount=2000` | Amount filter, newest first |
| 4.5 | GET | `/api/incomes?user_id=1&source=salary` | Source filter ignores case (`LOWER()`) |
| 4.6 | GET | `/api/users/1/expenses?size=3` | Nested route: one user's expenses |
| 4.7 | GET | `/api/expenses/1` | One record by id |

Response of 4.3:

```json
{
  "data": [
    {"id": 15, "user_id": 1, "category_id": 4, "amount": "1599.00", "expense_date": "2026-12-20", "description": "Jacket"},
    {"id": 14, "user_id": 1, "category_id": 1, "amount": "250.50", "expense_date": "2026-12-15", "description": "Lunch"}
  ],
  "count": 2, "page": 1, "pages": 3, "size": 2, "total": 5
}
```

Say: "Amounts come back as strings like `\"1599.00\"`. Money is `Decimal` in Python and `NUMERIC(12,2)` in the
database, never `float`, because `0.1 + 0.2` is `0.30000000000000004` in floats."

## 5. Write APIs: create a full flow (12 min)

Tell a story: "A new user, Priya, joins, creates a category, adds an expense and an income, then checks her balance."

### 5.1 Create a user: `POST /api/users`

```json
{"name": "  Priya Desai ", "email": "  Priya.Desai@Example.com "}
```

Response `201`:

```json
{"id": 3, "name": "Priya Desai", "email": "priya.desai@example.com"}
```

Say: "The service trims spaces and lowercases the email, so the same email can't be saved twice in different case."

### 5.2 Create a category: `POST /api/categories`

```json
{"user_id": 3, "name": "Travel", "description": "Trips and hotels"}
```

Response `201`: `{"id": 7, "user_id": 3, "name": "Travel", "description": "Trips and hotels"}`

### 5.3 Create an expense: `POST /api/expenses`

```json
{
  "user_id": 3,
  "category_id": 7,
  "amount": "2450.75",
  "description": "Goa flight",
  "expense_date": "2026-12-22"
}
```

Response `201`:

```json
{"id": 19, "user_id": 3, "category_id": 7, "amount": "2450.75", "expense_date": "2026-12-22", "description": "Goa flight"}
```

### 5.4 Update the expense: `PUT /api/expenses/19`

```json
{
  "user_id": 3,
  "category_id": 7,
  "amount": "2600.00",
  "description": "Goa flight (changed)",
  "expense_date": "2026-12-22"
}
```

Response `200` with the new amount. Say: "The id comes from the URL, not the body. If expense 19 didn't exist,
we'd get 404 before any body check."

### 5.5 Add an income: `POST /api/incomes`

```json
{
  "user_id": 3,
  "source": "Freelance",
  "amount": "15000.00",
  "description": "Logo design",
  "income_date": "2026-12-20"
}
```

Response `201`: `{"id": 6, "user_id": 3, "source": "Freelance", "amount": "15000.00", ...}`

### 5.6 Check her balance: `GET /api/reports/balance?user_id=3`

```json
{"user_id": 3, "from": null, "to": null, "income": "15000.00", "expense": "2600.00", "balance": "12400.00"}
```

## 6. Error handling and business rules (10 min)

Say: "Every error has the same shape: `error`, `message` and, for validation, `details` per field."

| # | Request | Body | Status | Response |
| --- | --- | --- | --- | --- |
| 6.1 | POST `/api/users` | `{"name": "", "email": "not-an-email"}` | 400 | `details: {"name": "is required", "email": "must be a valid email address"}` |
| 6.2 | POST `/api/users` | `{"name": "Priya Two", "email": "priya.desai@example.com"}` | 409 | `Email is already in use` |
| 6.3 | POST `/api/categories` | `{"user_id": 3, "name": "Travel"}` | 409 | `Category name already exists for this user` |
| 6.4 | POST `/api/expenses` | see JSON A below | 400 | All 4 field errors at once |
| 6.5 | POST `/api/expenses` | see JSON B below | 400 | `category_id: does not belong to this user` |
| 6.6 | DELETE `/api/categories/7` | none | 409 | `Category is in use and cannot be deleted` |
| 6.7 | PATCH `/api/expenses/19` | `{"amount": 1}` | 405 | Header `Allow: GET, PUT, DELETE` |
| 6.8 | GET `/api/expenses/99999` | none | 404 | `Expense 99999 not found` |
| 6.9 | GET `/api/expenses?size=500` | none | 400 | `Query parameter 'size' must be at most 100` |
| 6.10 | GET `/api/reports/balance` | none | 400 | `Query parameter 'user_id' is required` |
| 6.11 | GET `/api/nothing` | none | 404 | `No route for GET /api/nothing` |

JSON A, many mistakes at once:

```json
{"user_id": "abc", "category_id": 0, "amount": -50, "expense_date": "2030-01-01"}
```

```json
{
  "error": "validation_error",
  "message": "Invalid expense data",
  "details": {
    "user_id": "must be a positive integer",
    "category_id": "must be a positive integer",
    "amount": "must be greater than 0",
    "expense_date": "cannot be in the future"
  }
}
```

JSON B, Priya (user 3) uses Ravi's category 1 (Food):

```json
{"user_id": 3, "category_id": 1, "amount": "100.00", "expense_date": "2026-12-22"}
```

What to say for each:
- 6.1 / 6.4: "The validator collects every problem, so the client fixes all fields in one go."
- 6.2 / 6.3: "The database `UNIQUE` constraint catches duplicates; the repository turns it into 409."
- 6.5: "A business rule in the service: you can only use your own categories."
- 6.6: "`ON DELETE RESTRICT` in `schema.sql` protects categories that still have expenses."
- 6.7: "The path exists but the method doesn't: 405 with an `Allow` header, like real frameworks."
- 6.9: "Page size is capped at 100 so nobody can ask for a million rows."

Show `logs/app.log`: every request is logged with method, path and status.

## 7. Reports (5 min)

| Method | URL | Result on fresh data |
| --- | --- | --- |
| GET | `/api/reports/balance?user_id=1` | income `237000.00`, expense `68659.00`, balance `168341.00` |
| GET | `/api/reports/balance?user_id=1&from=2026-12-01&to=2026-12-31` | income `75000.00`, expense `21809.75`, balance `53190.25` |
| GET | `/api/reports/category-expenses?user_id=1` | Rent `54000.00`, Shopping `8097.00`, Food `3312.00`, Transport `3250.00` |
| GET | `/api/reports/monthly-expenses?user_id=1&year=2026` | 12 months; Oct `22469.50`, Nov `24379.75`, Dec `21809.75` |
| GET | `/api/reports/monthly-income?user_id=1&year=2026` | Oct `75000.00`, Nov `87000.00`, Dec `75000.00` |

Category report response:

```json
{
  "user_id": 1, "from": null, "to": null,
  "categories": [
    {"category_id": 2, "category": "Rent", "count": 3, "total": "54000.00"},
    {"category_id": 4, "category": "Shopping", "count": 3, "total": "8097.00"},
    {"category_id": 1, "category": "Food", "count": 6, "total": "3312.00"},
    {"category_id": 3, "category": "Transport", "count": 3, "total": "3250.00"}
  ],
  "total": "68659.00"
}
```

Say: "PostgreSQL does the maths with `GROUP BY`, `SUM` and `COALESCE`. Months with no data still show `0.00`."

## 8. Code walkthrough: one request end to end (5 min)

Follow `POST /api/expenses` through the files, in order:

1. `minihttp/handler.py`: builds a `Request`, asks the router for a match.
2. `minihttp/router.py`: `POST /api/expenses` matches `create_expense`.
3. `app/routes/expense_routes.py`: `service.create_expense(request.json())`.
4. `app/services/expense_service.py`: validate → check the category owner → `Expense.from_dict` → `store.create`.
5. `app/validators/expense_validator.py`: field checks; raises `ValidationError` (400) with all errors.
6. `app/database/repositories/base_repository.py`: `INSERT ... VALUES (%s, ...) RETURNING ...` inside `get_transaction()`.
7. `app/database/connection.py`: `get_transaction()` commits on success, rolls back on any error.
8. Back in `handler.py`: `Response(201, ...)` is sent as JSON.

## 9. Clean up (1 min, optional)

Remove the demo rows in this order (expense and income first, because the category is protected):

| Method | URL | Status |
| --- | --- | --- |
| DELETE | `/api/expenses/19` | 204 |
| DELETE | `/api/incomes/6` | 204 |
| DELETE | `/api/categories/7` | 204 (works now, no expenses left) |
| DELETE | `/api/users/3` | 204 |

## 10. Wrap-up and questions (5 min)

Say:
- What I learned: Python classes, decorators, context managers, generators, `Decimal`, packages and modules,
  parameterized SQL, connection pooling, and how a web framework works inside.
- What I'd add next: authentication (JWT), automated tests, a budgets API, and Docker.
- For likely questions and short answers, see `DEMO-GUIDE.md` → "Likely demo questions".

## If something goes wrong

| Problem | Fix |
| --- | --- |
| `/health` shows `database: down` | Start PostgreSQL; check the password in `.env` |
| `/api/health` returns 404 | Use `/health` (no `/api` prefix) |
| New ids are not 3 / 7 / 19 / 6 | The data wasn't reset: run `schema.sql` then `seed.sql` again |
| Totals differ from this script | Same cause: reset the database |
| Port 8000 already in use | Stop the old server (Ctrl+C) or start with `set PORT=8001` |
| 400 "Request body is empty" or "is not valid JSON" | Set the body type to **raw → JSON** in the API client and check the commas and quotes |
