---
description: Create or update the feature doc in docs/features/ for an Expense POC feature, from the code and git history.
argument-hint: "[feature | paths | MR-number | branch] [--new | --enhance] [--base branch]"
---
Arguments: $ARGUMENTS

## Source
- Same base and modes as `/review-code` (empty → `BASE...HEAD`; paths; PR number; branch). Base from `.claude/review-config.json` `baseBranch`.
- Feature name → grep the code for its files: `app/routes/<feature>_routes.py`, `app/services/<feature>_service.py`, `app/models/<feature>.py`, `app/validators/<feature>_validator.py`, `app/database/repositories/<feature>_repository.py`, its table in `app/database/schema.sql`, tests in `tests/`.
- The "why": `git log` of those files, the PR description, and the step guide in `documentation/` (e.g. `documentation/20-incomes-api.md`).
- Several features match → ask which one.

## New or enhance
- `docs/features/<feature>.md` exists → ENHANCE, else NEW; `--new` / `--enhance` override.
- NEW sections: `Updated: <date>`, Overview, Why, How it works (mermaid when 3+ parts), Usage (curl or Postman request names), Configuration, API (method, path, status codes, body shape — `api-design.md`), Files, Security, Testing, Limitations, Changelog. Drop empty sections.
- ENHANCE: edit only the affected sections, remove outdated text, add `## Migration` for a breaking change, update `Updated:`, add a Changelog line.

## Rules
- Only facts from the code; unknown → `TODO:`.
- No secrets: env vars by name only (`DB_PASSWORD`), never values from `.env`.
- ≤120 lines per doc; longer → split and link.
- Update the **Features** table in `docs/README.md` (feature, link, date, one-line summary); create `docs/README.md` if missing.
- Docs go only in `docs/features/`; never in `.claude/`, `app/` or `documentation/`.
- Keep the token budget: < 100,000 tokens per run; read only the files found by grep.
- Do not commit; suggest a commit header like `Add incomes feature doc`.

## Examples
```
/feature-docs incomes
/feature-docs categories --enhance
/feature-docs app/routes/report_routes.py
/feature-docs 12
/feature-docs users --new
```
