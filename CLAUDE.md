# CLAUDE.md

Context for Claude Code sessions in this project.

## What this project is
A **learning POC**: an Expense & Finance Management System. The developer is learning **Python Core** by building it. They already know JavaScript, React, Node.js/Express, MySQL, and basic Java/Spring Boot. The finished POC will be shown to their team in a **60-minute demo** (changed from 30 min on 22 Dec; agenda in [documentation/demo-plan-60min.md](documentation/demo-plan-60min.md)).

**Time available:** 4–5 hours per weekday; weekends optional (buffer only, use if behind by Fri 18 Dec). Lesson format from 14 Dec: combine sub-parts, one exercise + 2 questions per step, full explanations only for concepts new to Python.

**Update 25 Dec: demo window is Mon 28 – Thu 31 Dec 2026 (exact day not fixed).** Plan for the earliest day: the demo pack must be ready by the morning of Mon 28 Dec. All code is done; only the demo pack remains.

The full approved plan is in [documentation/00-project-plan.md](documentation/00-project-plan.md). It covers architecture, feature list, topic mapping, DB schema, endpoints, roadmap, and the demo agenda. Read it before starting a new step.

## Fixed decisions (do not change without asking)
- **Python only.** Node.js appears only in comparison tables and small snippets in explanations. Never create Node.js code, folders, or projects.
- **No framework:** no FastAPI, Flask, or Django. The HTTP API is built by hand with `http.server` (`ThreadingHTTPServer`), `json`, and `urllib.parse`. FastAPI was removed from the plan.
- **No `cli/` folder.** Phase 2 topics are built directly as `app/` layers and checked with unit tests (`unittest`).
- **Entry point:** `app/main.py`, run with `python -m app.main` (in Phase 3 it starts the HTTP server).
- **Database (Phase 4):** PostgreSQL + `psycopg` (v3) + `psycopg_pool`. Use parameterized queries only. Money is `Decimal` in Python and `NUMERIC(12,2)` in SQL, never `float`.
- **Reusable base routing:** `minihttp/` (formerly `app/core/`) is a generic mini framework (Router, `APIGroup`, decorators, Request/Response, central error handler, middleware). `BaseRepository` / `BaseCRUDService` make each new API a few small files.
- **Keep `minihttp/` separable:** it must never import from `app/` (standard library only, relative imports inside). Config such as port, host and body-size limit is passed in, not read from `app/config`. Generic errors (`AppError` etc.) live in `minihttp/errors.py`. **Done 25 Dec:** moved from `app/core/` to the top-level package `minihttp/` (option A); the app imports `from minihttp.<module> import ...`.
- Only external dependencies: `psycopg[binary]`, `psycopg_pool`. Dev-only tools (ruff, added 25 Dec) go in `requirements-dev.txt`, not `requirements.txt`.

## Structure
Top level: `minihttp/` (the framework) and `app/` (the Expense API).
`app/` holds: `main.py`, `config/`, `routes/` (route functions are the controllers; `helpers.py` = paging/query helpers), `services/`, `models/`, `database/repositories/`, `utils/` (`logger`, `decorators`, `dates`), `validators/` (`rules.py` = shared checks). (`controllers/`, `exceptions/` and `hello_routes.py` were removed in the 25 Dec clean-up; errors live in `minihttp/errors.py`.)
Code style (25 Dec): every module starts with a docstring saying what it is for; every class/function has a docstring; imports are grouped stdlib → third-party (psycopg) → `minihttp` → `app`.
Also: `tests/unit`, `tests/integration`, `logs/`, `data/` (JSON storage and CSV exports; git-ignored), `examples/` (Books API on `minihttp`), `postman/`, `documentation/` (step guides, plan, demo pack) and `docs/` (feature docs + code-review reports).

## Environment
- Windows. The developer uses **Command Prompt (cmd)**. Activate the venv with `.venv\Scripts\activate.bat` (PowerShell: `.\.venv\Scripts\Activate.ps1`).
- Python 3.14 from the Python Install Manager. Plain `pip` is **not** on PATH outside the venv, so use `python -m pip`.
- The venv is `.venv/` in the project root.

## Experience
- Team: **0–3 years**. Code Claude writes: simple, explicit code · small single-purpose functions · no clever one-liners, metaprogramming or patterns the project does not already use · a short "why" comment on non-obvious lines · explain each change step by step

## Commands
| Task | Command |
| --- | --- |
| install | `python -m pip install -r requirements.txt` · dev tools: `python -m pip install -r requirements-dev.txt` |
| run | `python -m app.main` (API on `http://127.0.0.1:8000`, try `/health`) |
| lint | `python -m ruff check app minihttp tests examples` (fix: `--fix`) — baseline 8 pre-existing errors |
| build check | `python -m compileall -q app minihttp examples` |
| tests | `python -m unittest discover -s tests` (10 tests) |
| DB reset | pgAdmin: run `app/database/schema.sql`, then `seed.sql` |
| audit | TODO: confirm (none installed) |

## Env, database, testing, git
- Secrets only in `.env` (git-ignored, never read by Claude); keys listed in `.env.example`; read through `app/config/settings.py`.
- Database: PostgreSQL `expense_db` (psycopg 3 + pool). Seed data: 2 users / 6 categories / 18 expenses / 5 incomes; tests that write must clean up.
- Tests: `tests/unit/test_<module>.py` (no DB), `tests/integration/` (real DB).
- Git: work on `develop`, review base `main` (`.claude/review-config.json`); commit headers are one imperative sentence; no hooks; ticket/branch checks off.

## Skills and commands
| Name | Use |
| --- | --- |
| `code-guidelines/core-skills` | when writing code (incl. API + error rules); generated, locked — never edit |
| `code-guidelines/project-specific` | the project lead's rules; win on conflict |
| `project-code-review` | when reviewing |
| `/review-code` | review (focus `/review-code security`, PR `/review-code 12`, fix mode `--fix-all` / `--fix <IDs>`) |
| `/feature-docs` | create / update `docs/features/<feature>.md` |
| `/setup-project-context` | regenerate the toolkit |

## Docs
- `docs/README.md` = index of feature docs (`docs/features/`) and review reports (`docs/code-review/`, register `open-issues.md`).
- Docs first: read `docs/README.md` + the feature doc before changing code; after new / enhanced functionality ask whether to run `/feature-docs`.

## Rules for Claude
- Read `docs/README.md` + the feature doc before changing code.
- Before coding read `.claude/skills/code-guidelines/core-skills/SKILL.md`, then `.claude/skills/code-guidelines/project-specific/SKILL.md`.
- Header comment on new / updated functionality, author from `git config user.name` (`project-rules.md › Header comment`).
- Write code for the Experience years (0–3); it never relaxes security, validation, tests, lint, header comments or project rules.
- Reviews always run as a reviewer with 10+ years of experience, whatever the Experience years.
- Never edit `core-skills/` (generated + locked); project rules go in `project-specific/`.
- Run ruff + compileall after changes; never commit unless asked; never `--no-verify`; security checklist on every change.

## How to teach (important)
- Simple English. Explain new concepts with Node.js/JavaScript comparisons.
- **One small step at a time.** Never generate the whole project or several steps at once.
- For each step: explain the concept → small code piece → line-by-line explanation, including what happens internally and why → have the developer run it → an exercise → 2-3 understanding-check questions. Wait for their answers before moving on.
- Explain the reason behind design decisions.
- Update `documentation/` as features are built (it feeds the team demo).
- Teaching note (24 Dec): the developer often answers "no idea" to the understanding questions. Ask simpler, concrete questions (predict an output, pick from 2 options) instead of open "why" questions.

## Progress
- All phases, steps and the schedule history: [development.md](development.md). Keep it updated when a step is finished.
- Status (25 Dec): Phases 1–5 done; Phase 6 tests skipped (developer's decision); demo pack mostly done (Postman, diagrams, Books API, slides).
- **Next:** demo script, backup screenshots, DB reset on demo morning, rehearsal. Demo: any day 28–31 Dec; be ready by Mon 28 morning.
