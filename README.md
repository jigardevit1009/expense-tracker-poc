# Expense & Finance Management System (Python POC)

A learning POC built with plain Python (`http.server`, no framework) and PostgreSQL (`psycopg`).

## Setup
```bat
cd expense-management-poc
python -m venv .venv
.venv\Scripts\activate.bat        &:: cmd   (PowerShell: .\.venv\Scripts\Activate.ps1)
python -m app.main
```

## Structure
| Folder | Purpose |
|---|---|
| `app/main.py` | Entry point (starts the HTTP server from Phase 3) |
| `app/core` | Our own mini framework: request, response, router, handler |
| `app/config` | Settings loaded from environment variables |
| `app/routes` | Route registration per module |
| `app/controllers` | HTTP layer: reads the request, returns the response |
| `app/services` | Business rules |
| `app/models` | Data classes (User, Expense, Money, ...) |
| `app/database` | Connection pool, transactions, repositories (SQL) |
| `app/validators` | Input validation |
| `app/exceptions` | Custom error classes |
| `app/utils` | Logging, pagination, dates, decorators |
| `tests` | Unit and integration tests |
| `logs`, `data` | Runtime output (git-ignored) |
| `documentation` | Architecture, ERD, API docs, demo script |
