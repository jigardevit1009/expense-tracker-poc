# Lint and build checks

| Item | Value | Source |
| --- | --- | --- |
| Linter | ruff 0.17.8 (dev tool, `requirements-dev.txt`) | user |
| Config | `ruff.toml` | user |
| Rules | `E4, E7, E9, F` (ruff defaults) + `C901, PLR0912, PLR0913, PLR0915` | user |
| Formatter | none (no `ruff format`) | user |
| Type-check | none | user |
| Build check | `compileall` | user |

## Commands (Windows cmd, project root, venv active or full path)
- Lint changed files: `.venv\Scripts\python.exe -m ruff check <files>`
- Lint everything: `.venv\Scripts\python.exe -m ruff check app minihttp tests examples`
- Auto-fix (unused imports and other safe fixes): `.venv\Scripts\python.exe -m ruff check --fix <files>`
- Build check: `.venv\Scripts\python.exe -m compileall -q app minihttp examples`
- Install the tools on a new machine: `python -m pip install -r requirements-dev.txt`

## Limits (new and changed code)
| Limit | Value | ruff rule | Source |
| --- | --- | --- | --- |
| Cyclomatic complexity | 10 | `C901` (`[lint.mccabe] max-complexity`) | user |
| Parameters per function | 5 | `PLR0913` (`max-args`) | user |
| Branches per function | 12 | `PLR0912` (`max-branches`) | user |
| Statements per function | 50 | `PLR0915` (`max-statements`) | user |
| Unused imports / variables | on | `F401`, `F841` | user |
| Nesting depth | off (no stable ruff rule) | — | user |
| File size | off (no ruff rule) | — | user |
| Line length | off (`E501` not selected; 168 lines are over 88 today) | — | user |

## Baseline (25 Dec 2026, `ruff check app minihttp tests examples`): 8 errors, all pre-existing
- `PLR0913` ×6: `expense_repository.py:25`, `income_repository.py:20`, `models/expense.py:10`, `models/income.py:10`, `expense_service.py:19`, `income_service.py:14`
- `C901` ×2: `expense_validator.py:13` (12 > 10), `income_validator.py:15` (13 > 10)
- These are Pre-existing in reviews; a change that touches one of these functions fixes it or keeps it no worse.

## Rules
- Zero ruff errors in changed lines.
  ✅ `ruff check app/services/income_service.py` → `All checks passed!`
  ❌ committing with `F401 'datetime' imported but unused`
- A `# noqa` needs the rule code and a reason on the same line.
  ✅ `def find_page(self, user_id=None, ...):  # noqa: PLR0913 - filter keywords mirror the query params`
  ❌ `def find_page(...):  # noqa`
- Fix a complexity error by splitting the function into named helpers, not by `# noqa`.
  ✅ move the amount checks of `ExpenseValidator.validate` into a `_check_amount(data, errors)` helper
  ❌ `# noqa: C901` on `validate`
