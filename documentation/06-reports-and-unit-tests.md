# 06 - Report Calculations and Unit Tests

Reports are pure functions: a list of `Expense` objects goes in, a result comes out. No files, no network, so they are easy to test. Unit tests now check `Money` and the reports automatically.

Files: [app/services/report_service.py](../app/services/report_service.py), [tests/unit/test_money.py](../tests/unit/test_money.py), [tests/unit/test_reports.py](../tests/unit/test_reports.py)

Python topics covered: `lambda`, `functools.reduce`, `filter`, list comprehensions, generator expressions, `sorted(key=..., reverse=True)`, slicing, `collections.defaultdict`, `unittest`.

---

## 1. Python vs JavaScript

| JavaScript | Python |
|---|---|
| `arr.map(e => e.amount)` | `[e.amount for e in arr]` |
| `arr.filter(e => e.amount > x)` | `[e for e in arr if e.amount > x]` or `list(filter(lambda e: ..., arr))` |
| `arr.reduce((acc, e) => acc + e, 0)` | `reduce(lambda acc, e: acc + e, arr, 0)` (start value last) |
| `[...arr].sort(...)` | `sorted(arr, key=..., reverse=True)` (returns a new list) |
| `arr.slice(0, n)` | `arr[:n]` |
| `(totals[k] ?? 0) + x` | `defaultdict(Money)` then `totals[k] += x` |

## 2. The reports

| Function | Returns | Key idea |
|---|---|---|
| `total(expenses)` | `Money` | `reduce` with start value `Money("0")` |
| `total_by_category(expenses)` | `{category_id: Money}` | `defaultdict(Money)` + `+=` |
| `monthly_total(expenses, year, month)` | `Money` | generator expression + `is_in_month` + reuses `total` |
| `top_expenses(expenses, n=5)` | list of `Expense` | `sorted(key=lambda e: e.amount, reverse=True)[:n]` |
| `expenses_above(expenses, limit)` | list of `Expense` | `filter` + `lambda` |

Why it works with our own `Money` class:
- `acc + e.amount` and `+=` use `Money.__add__`.
- `sorted(key=lambda e: e.amount)` and `e.amount > limit` use `Money.__lt__` (Python flips `>` into `<`).
- The `reduce` start value `Money("0")` makes an empty list return `0.00`, and keeps `acc` a `Money` (without it, the first `Expense` becomes `acc` and `Expense + Money` fails).

## 3. Unit tests

| Jest | `unittest` |
|---|---|
| `describe(...)` | `class TestMoney(unittest.TestCase):` |
| `it(...)` | `def test_...(self):` (must start with `test_`) |
| `expect(a).toEqual(b)` | `self.assertEqual(actual, expected)` |
| `expect(fn).toThrow(TypeError)` | `with self.assertRaises(TypeError):` |
| `beforeEach` | `setUp(self)` |
| `npx jest` | `python -m unittest discover -v` |

Run from the project root:
```
python -m unittest discover -v
```
Current result: **9 tests, OK** (5 for `Money`, 4 for reports).

**FAIL vs ERROR:** FAIL = the test ran but the values did not match. ERROR = the test crashed (typo, bad input) before comparing.

## Common mistakes
| Mistake | Result | Fix |
|---|---|---|
| `limit > e` (whole expense) | `TypeError: Money vs Expense` | compare `e.amount` |
| `limit > e.amount` | returns expenses below the limit | `e.amount > limit` |
| `rs.tota(...)` | ERROR: `AttributeError`, "Did you mean 'total'?" | fix the name |
| `Money("250.50" + "1200")` | strings are joined → `250.501200` → wrong expected value | `Money("1450.50")` |
| `Money("")` | ERROR: `InvalidOperation` | a real amount |
| Comparing the list from `top_expenses` with a `Money` | always fails | `[0].amount` |
