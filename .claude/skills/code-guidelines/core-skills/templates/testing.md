# Testing — Expense POC (`unittest`)

## Commands (project root)
- All tests: `.venv\Scripts\python.exe -m unittest discover -s tests`
- One file: `.venv\Scripts\python.exe -m unittest tests.unit.test_money`
- Baseline (25 Dec 2026): 10 tests, all pass (`test_money.py`, `test_reports.py`).
- Coverage target: TODO: confirm (no coverage tool installed).

## Layout (detected: `tests/` tree)
```
tests/
├── __init__.py
├── unit/                         # no database, no network
│   ├── test_money.py             # app/models/money.py
│   ├── test_reports.py           # app/services/report_service.py
│   └── test_<module>.py          # e.g. test_expense_service.py, test_expense_validator.py
└── integration/                  # real expense_db; HTTP or repository level
    └── test_<resource>_api.py    # e.g. test_expenses_api.py
```
- One test file per module under test; file name `test_<module>.py` (needed by `discover`).
- Every folder under `tests/` has an `__init__.py`.
- A flow across resources goes in the file of the resource that owns the rule (category-owner rule → `test_expense_service.py`).

## Naming and structure
- One `unittest.TestCase` class per unit: `Test<Thing>`; methods `test_<result>_when_<condition>` (proposed — confirm; existing tests use `test_<behaviour>`).
  ✅ `def test_multiply_by_float_is_refused(self):` (`test_money.py:19`)
  ❌ `def test1(self):`
- Arrange-Act-Assert; one behaviour per test method.

## Mocking (no mock library needed)
- Services get their stores injected, so unit tests pass a small fake class instead of a repository.
  ✅ `ExpenseService(FakeStore(), FakeCategoryStore())`
  ❌ `ExpenseService(ExpenseRepository(), CategoryRepository())` in a unit test (needs PostgreSQL)
- Never call real external services; this project has none today.

## Every test file must cover (skip what does not apply)
- Happy path: status code + response body shape + DB state after writes.
- Validation: missing / wrong type / too long / unknown fields → 400 with `details`.
- Auth: not applicable until auth exists (`security.md`); owner rules → 400 (`_check_category_owner`).
- Not found → 404 · duplicate / in use → 409 · empty list · `size=101` → 400.
- Security: `' OR 1=1 --` in a text field is stored / searched as data · extra fields (e.g. `"is_admin": true`) ignored.
- Isolated: own test data; integration tests delete what they create in `tearDown` so the seed stays 2 users / 6 categories / 18 expenses / 5 incomes; no dependence on test order.

## When to add tests
- Every new / changed endpoint or service function → add or update tests in the layout above in the same change.
- Never edit an existing assertion to make a test pass; fix the code or ask.
