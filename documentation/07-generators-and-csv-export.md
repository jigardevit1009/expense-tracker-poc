# 07 - Generators and CSV Export

Expenses can be exported to a CSV file that opens correctly in Excel. Rows are produced one at a time by a generator, so memory use stays small even for large exports, and the same generator can later stream the CSV over HTTP.

Files: [app/services/export_service.py](../app/services/export_service.py), `expenses_in_month` in [app/services/report_service.py](../app/services/report_service.py), test in [tests/unit/test_reports.py](../tests/unit/test_reports.py)

Python topics covered: `yield`, generator functions, generator objects, `next()`, lazy evaluation, the `csv` module, `newline=""`.

---

## 1. Generators: Python vs JavaScript

| JavaScript | Python |
|---|---|
| `function* gen() { yield 1; }` | `def gen(): yield 1` (any function with `yield`) |
| `gen.next().value` | `next(g)` |
| `for (const x of gen())` | `for x in gen():` |
| `[...gen()]` | `list(gen())` |

- Calling a generator function **does not run its body**: it returns a generator object.
- The body runs step by step: it runs until a `yield`, hands out one item, pauses, and resumes there on the next request.
- A generator can be used **only once**; after the last item it is empty.
- `(e for e in items if ...)` is a generator expression: the one-line form of a generator function.

## 2. CSV export

```python
def expense_rows(expenses):
    yield CSV_HEADER
    for e in expenses:
        yield [e.id, e.expense_date.isoformat(), e.category_id,
               str(e.amount.amount), e.description or ""]


def export_csv(expenses, file_path="data/expenses.csv"):
    ...
    with open(path, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(expense_rows(expenses))
```

Output:
```
id,expense_date,category_id,amount,description
1,2026-12-14,2,250.50,"Lunch, with ""team"" ☕"
2,2026-12-15,3,99.00,
```

Design decisions:
- **`csv.writer`, never `",".join(...)`**: commas and quotes inside a description are escaped correctly.
- **`newline=""`**: on Windows, without it Excel shows an empty line between every row (the `csv` module writes its own line endings).
- **`encoding="utf-8"`**: keeps ₹ and emoji.
- **`e.description or ""`**: an empty cell, not the text `None`.

## 3. `expenses_in_month`: a filtering generator

```python
def expenses_in_month(expenses, year, month):
    for e in expenses:
        if e.is_in_month(year, month):
            yield e
```
It only hands out matching expenses; the caller decides what to do with them:
```python
rs.total(rs.expenses_in_month(expenses, 2026, 12))   # same as monthly_total
```
Small single-purpose functions can be combined.

## Common mistakes
| Mistake | Result | Fix |
|---|---|---|
| Bare `yield` | yields `None` | `yield e` |
| `return value` inside a generator | the value is thrown away; the generator stops | yield items; let the caller total them |
| `if e in month` | `TypeError`: an int is not a collection | `e.is_in_month(year, month)` |
| Using a generator twice | second use is empty | call the function again |
| No `newline=""` | blank lines between rows in Excel | always pass it for CSV |
