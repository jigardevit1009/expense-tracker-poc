# Architecture

Slide version: [diagrams/architecture.svg](diagrams/architecture.svg) (1280×720, opens in any browser).

## Layers
Each layer has one job and only talks to the layer below it.

```mermaid
flowchart LR
    C[Client<br/>Postman / browser]
    subgraph M["minihttp/ (reusable, stdlib only)"]
        H[handler.py<br/>central errors] --> RQ[request.py / response.py]
        RQ --> R[router.py<br/>404 / 405]
        E[errors.py<br/>AppError → 4xx]
    end
    subgraph A["app/ (Expense API)"]
        RT[routes/<br/>controllers] --> S[services/<br/>business rules]
        S --> V[validators/]
        S --> RP[repositories/<br/>SQL only]
        RP --> CN[connection.py<br/>pool + transactions]
    end
    DB[(PostgreSQL<br/>expense_db)]
    C <--> H
    R --> RT
    CN <--> DB
```

| Layer | Knows about | Does not know about |
|---|---|---|
| `minihttp/` | HTTP, JSON, routing | anything in `app/` (it never imports from it) |
| `routes/` | `Request`, `Response`, services | SQL |
| `services/` | validators, models, repositories (injected) | HTTP |
| `repositories/` | SQL, `psycopg`, models | HTTP, business rules |

Because the service receives its store from outside (`ExpenseService(store, category_store)`), the JSON file store could be swapped for PostgreSQL with a one-line change.

## One request: `POST /api/expenses`

```mermaid
sequenceDiagram
    participant P as Postman
    participant H as minihttp handler
    participant R as Router
    participant RT as expense_routes
    participant S as ExpenseService
    participant V as ExpenseValidator
    participant RP as ExpenseRepository
    participant DB as PostgreSQL
    P->>H: POST /api/expenses {json}
    H->>H: Request.from_handler (body > 1 MB → 413)
    H->>R: resolve(method, path)
    R-->>H: route function + path params (or 404 / 405)
    H->>RT: create_expense(request)
    RT->>S: create_expense(request.json())
    S->>V: validate(data)
    V-->>S: all field errors at once (400 + details)
    S->>RP: find category (owner rule → 400)
    S->>RP: create(expense)
    RP->>DB: INSERT ... VALUES (%s, ...) RETURNING *
    DB-->>RP: new row (inside get_transaction: commit)
    RP-->>S: Expense.from_row(row)
    S-->>RT: Expense
    RT-->>H: Response(201, expense.to_dict())
    H-->>P: 201 JSON
```

**Error path:** anything that raises an `AppError` (from the validator, the service, the repository or `minihttp` itself) is caught once in `handler.py` and becomes JSON:

| Exception | Status | Example |
|---|---|---|
| `ValidationError` | 400 | negative amount, broken JSON, FK to a missing user |
| `NotFoundError` | 404 | `GET /api/expenses/9999`, unknown path |
| `MethodNotAllowedError` | 405 + `Allow` header | `PATCH /api/expenses/1` |
| `ConflictError` | 409 | duplicate email, category still in use |
| `PayloadTooLargeError` | 413 | body over 1 MB |
| any other exception | 500 | full traceback in `logs/app.log`, a generic message to the client |

Database errors are translated in `BaseRepository._db_errors()`: `UniqueViolation` → 409, `ForeignKeyViolation` → 400 (or 409 on delete). A failure inside `get_transaction()` rolls back, so a request never leaves half-written data.

## Packages

```mermaid
flowchart TB
    subgraph minihttp
        init[__init__.py<br/>public names]
        handler --> request & response & router & errors
    end
    subgraph app
        main[main.py] --> routes --> services --> repositories --> connection
        services --> validators & models
        main --> config
    end
    main -->|imports| minihttp
    routes -->|imports| minihttp
```

The arrows only go from `app` to `minihttp`. That is why `minihttp/` can be reused by another project (the Books API in the demo) without changes.
