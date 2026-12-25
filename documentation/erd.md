# Database (ERD)

Slide version: [diagrams/erd.svg](diagrams/erd.svg) (1280×720). Source of truth: [app/database/schema.sql](../app/database/schema.sql).

```mermaid
erDiagram
    users ||--o{ categories : "owns (CASCADE)"
    users ||--o{ expenses : "spends (CASCADE)"
    users ||--o{ incomes : "earns (CASCADE)"
    categories ||--o{ expenses : "groups (RESTRICT)"

    users {
        BIGSERIAL id PK
        VARCHAR(100) name
        VARCHAR(255) email UK
        TIMESTAMPTZ created_at
        TIMESTAMPTZ updated_at
    }
    categories {
        BIGSERIAL id PK
        BIGINT user_id FK
        VARCHAR(50) name
        VARCHAR(255) description
        TIMESTAMPTZ created_at
        TIMESTAMPTZ updated_at
    }
    expenses {
        BIGSERIAL id PK
        BIGINT user_id FK
        BIGINT category_id FK
        NUMERIC amount "12,2 and > 0"
        VARCHAR(255) description
        DATE expense_date
        TIMESTAMPTZ created_at
        TIMESTAMPTZ updated_at
    }
    incomes {
        BIGSERIAL id PK
        BIGINT user_id FK
        VARCHAR(100) source
        NUMERIC amount "12,2 and > 0"
        VARCHAR(255) description
        DATE income_date
        TIMESTAMPTZ created_at
        TIMESTAMPTZ updated_at
    }
```

## Rules the database enforces

| Rule | Where | What the API returns |
|---|---|---|
| `CHECK (amount > 0)` | expenses, incomes | 400 (the validator catches it first) |
| `UNIQUE (email)` (`users_email_key`) | users | 409 "Email is already in use" |
| `UNIQUE (user_id, name)` (`uq_category_user_name`) | categories | 409; two users may still have the same category name |
| `ON DELETE CASCADE` | categories, expenses, incomes → users | deleting a user removes their rows |
| `ON DELETE RESTRICT` | expenses → categories | 409 "in use" when a category still has expenses |
| `NUMERIC(12,2)` | every amount | exact money; Python reads it as `Decimal`, never `float` |
| Indexes `(user_id, expense_date)`, `(category_id)`, `(user_id, income_date)` | expenses, incomes | match the list filters and the reports |
| Trigger `set_updated_at()` | all 4 tables | `updated_at` changes on every `UPDATE` (MySQL: `ON UPDATE CURRENT_TIMESTAMP`) |

One rule lives in Python, not SQL: an expense's category must belong to the same user (`ExpenseService._check_category_owner`, 400).

## Reset the demo data
In pgAdmin: select `expense_db` → Tools → Query Tool → open and run `schema.sql`, then `seed.sql`.
Or with `psql` (if it is on PATH):
```cmd
psql -U postgres -d expense_db -f app\database\schema.sql
psql -U postgres -d expense_db -f app\database\seed.sql
```
Result: 2 users, 6 categories, 18 expenses, 5 incomes.
