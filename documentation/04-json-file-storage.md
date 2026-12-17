# 04 - JSON File Storage (`FileExpenseStore`)

Expenses are saved in `data/expenses.json` until PostgreSQL arrives in Phase 4. The method names match the future database repository (`create`, `find_all`, `find_by_id`, `update`, `delete`), so swapping the file store for the database will not change the services.

File: [app/database/file_store.py](../app/database/file_store.py)

Python topics covered: `with open(...)` (context managers), `json.load` / `json.dump`, `pathlib.Path`, `encoding="utf-8"`, `enumerate`, list comprehensions, a generator expression with `max(..., default=0)`.

---

## 1. Files: Python vs Node.js

| Node.js | Python |
|---|---|
| `fs.readFileSync(p, "utf8")` | `with open(p, "r", encoding="utf-8") as f: f.read()` |
| `JSON.parse(text)` | `json.load(f)` / `json.loads(text)` |
| `JSON.stringify(obj, null, 2)` | `json.dump(obj, f, indent=2)` / `json.dumps(obj, indent=2)` |
| `fs.existsSync(p)` | `Path(p).exists()` |
| `fs.mkdirSync(d, {recursive: true})` | `Path(d).mkdir(parents=True, exist_ok=True)` |

## 2. `with`: context managers

```python
with open(self.file_path, "r", encoding="utf-8") as f:
    return json.load(f)
```
`with` guarantees the file is closed when the block ends, **even if an error happens inside** (for example a corrupted JSON file). It is short for:
```python
f = open(path)
try:
    return json.load(f)
finally:
    f.close()
```
The same idea will be used in Phase 4 for database transactions: commit on success, rollback on error.

## 3. How the store works

| Method | What it does | Error |
|---|---|---|
| `create(expense)` | next id = highest id + 1 (like `BIGSERIAL`), appends, saves | – |
| `find_all()` | all rows as `Expense` objects | – |
| `find_by_id(id)` | one `Expense` | `NotFoundError` (404) |
| `update(expense)` | replaces the row with the same id, saves | `NotFoundError` (404) |
| `delete(id)` | removes the row, saves | `NotFoundError` (404) |

Design decisions:
- **Objects in, objects out**: the file holds plain dicts (`to_dict()`); callers get `Expense` objects (`from_dict()`).
- **Missing file = empty list**: the first run needs no setup; `_write_all` creates `data/` if needed.
- **`encoding="utf-8"` always**: Windows does not default to UTF-8, so `₹` or emoji could be saved wrongly.
- **Raise `NotFoundError`, don't return `None`**: the caller cannot forget to check, and the Phase 3 error handler turns it into a 404 automatically.
- **`max((row["id"] for row in rows), default=0) + 1`**: a generator expression gives the ids one by one; `default=0` handles the empty list, so the first id is 1.
- **Limits (why we move to PostgreSQL)**: the whole file is read and rewritten on every change, and two requests writing at the same time could overwrite each other.

## 4. `update` and `enumerate`
```python
for i, row in enumerate(rows):
    if row["id"] == expense.id:
        rows[i] = expense.to_dict()
        self._write_all(rows)
        return expense
raise NotFoundError(f"Expense {expense.id} not found")
```
`enumerate` gives the index and the item together (like `forEach((row, i) => ...)`). Assigning to the loop variable (`row = ...`) would not change the list; `rows[i] = ...` does.

## Try it
```python
from app.database.file_store import FileExpenseStore
from app.models.expense import Expense
store = FileExpenseStore()
store.create(Expense.from_dict({"user_id": 1, "category_id": 2, "amount": "250.50", "expense_date": "2026-12-14"}))
store.find_all()
```
Then open `data/expenses.json`. Restart the REPL and call `find_all()` again: the data is still there.

## Common mistakes
| Mistake | Result | Fix |
|---|---|---|
| `for row in self._read_all():` in `update` | the list is lost; nothing to save | `rows = self._read_all()` first |
| `rows[i] == ...` | a comparison; nothing changes, no error | `=` assigns |
| `row[i] = ...` | changes one dict, not the list | `rows[i]` |
| `rows[id]` | `id` is a built-in function → `TypeError` | `rows[i]` |
| Deleting the replace line | "success" but the file is unchanged | keep `rows[i] = expense.to_dict()` |
| No `encoding="utf-8"` | wrong characters on Windows | always pass it |
