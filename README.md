# Expense & Finance Management System (Python POC)

A learning POC built with plain Python (`http.server`, no web framework) and PostgreSQL (`psycopg`).
It has two parts:
- **`minihttp/`**: a tiny reusable web framework (standard library only).
- **`app/`**: the Expense & Finance API built on top of it.

## Setup
```bat
cd expense-management-poc
python -m venv .venv
.venv\Scripts\activate.bat        &:: cmd   (PowerShell: .\.venv\Scripts\Activate.ps1)
python -m pip install -r requirements.txt
copy .env.example .env            &:: then put your PostgreSQL password in .env
```
Create the database `expense_db`, then run `app/database/schema.sql` and `app/database/seed.sql` in pgAdmin.

## Run
```bat
python -m app.main                       &:: API on http://127.0.0.1:8000 (try /health)
python -m unittest discover -s tests     &:: unit tests
python -m app.database.sql_injection_demo
python -m app.database.transaction_demo
python -m examples.books_api             &:: a second app on minihttp (add --serve for port 8001)
```

## Structure
| Folder | Purpose |
|---|---|
| `minihttp/` | Our own mini framework: `Request`, `Response`, `Router` / `APIGroup`, `make_handler`, `errors`. Never imports from `app/`. |
| `app/main.py` | Entry point: builds the router, opens the DB pool, starts the server |
| `app/config` | Settings loaded from `.env` and environment variables |
| `app/routes` | One file per API; each route function is the controller. `helpers.py` holds paging and query helpers |
| `app/services` | Business rules (normalising input, the category-owner rule, reports) |
| `app/models` | Data classes: `User`, `Category`, `Expense`, `Income`, `Money` |
| `app/validators` | Input validation; `rules.py` holds the shared checks |
| `app/database` | Connection pool + `get_transaction()`, repositories (SQL), `schema.sql`, `seed.sql`, demo scripts |
| `app/utils` | Logging setup, decorators, date helpers |
| `examples` | `books_api.py`: an unrelated in-memory Books API built only on `minihttp/` |
| `tests` | Unit tests |
| `logs`, `data` | Runtime output (git-ignored) |
| `documentation` | Step guides, project plan, demo plan |

Request flow: `http.server → minihttp handler → Router → route → service → repository → PostgreSQL`.

Diagrams: [architecture](documentation/architecture.md) ([SVG](documentation/diagrams/architecture.svg)) · [database ERD](documentation/erd.md) ([SVG](documentation/diagrams/erd.svg)).
