# 02 - Models: `Money`, `User`, `Expense`

The model layer holds the app's data as Python classes. Every other layer (storage, services, HTTP, database) passes these objects around.

Files: [app/models/money.py](../app/models/money.py), [app/models/user.py](../app/models/user.py), [app/models/expense.py](../app/models/expense.py)

Python topics covered: classes, `__init__`, `self`, `@property`, `__repr__` / `__str__`, `Decimal`, operator overloading, `NotImplemented`, `__hash__`, `@classmethod`, keyword arguments, `dict.get`, `datetime.date`.

---

## 1. Classes: Python vs JavaScript

| JavaScript | Python |
|---|---|
| `constructor(...)` | `__init__(self, ...)` |
| `this` (hidden) | `self` (explicit first parameter) |
| `new Money(10)` | `Money(10)` (no `new`) |
| `get amount()` | `@property def amount(self)` |
| `static fromJSON(d)` | `@classmethod def from_dict(cls, d)` |
| `toString()` | `__str__` (user view) / `__repr__` (developer view) |

`__init__` runs **every time an object is created**. Python creates the empty object, then calls `__init__(that_object, ...)`, which is why `self` is the first parameter.

---

## 2. `Money`: exact money with `Decimal`

```python
>>> 0.1 + 0.2
0.30000000000000004          # float: wrong for money (same in JS)
>>> Decimal("0.1") + Decimal("0.2")
Decimal('0.3')               # exact
```

Design decisions:
- **`Decimal(str(amount))`**: the float `0.1` is already slightly wrong in memory, and `Decimal(0.1)` copies that error. Converting to a string first gives the exact value.
- **Rounded to 2 places** with `quantize(Decimal("0.01"), ROUND_HALF_UP)`.
- **Read-only**: `amount` is a `@property` with no setter, so `m.amount = 5` raises an error.
- **Immutable**: every operation returns a **new** `Money`. If `+` changed the object, two variables pointing to the same `Money` would both change, which would silently corrupt expense data.

### Operator overloading
Operators are method calls with special names. `a + b` runs `a.__add__(b)`.

| Operator | Method | Accepts |
|---|---|---|
| `a + b`, `a - b` | `__add__`, `__sub__` | Money |
| `a == b` | `__eq__` | Money (compares the value, not the identity) |
| `a < b` | `__lt__` | Money (also makes `sorted`, `min`, `max` and `>` work) |
| `a * n`, `n * a` | `__mul__`, `__rmul__` | `int` or `Decimal` (price × quantity); `float` is refused |

```python
>>> Money("100.50") + Money("20.25")
Money('120.75')
>>> 3 * Money("49.99")
Money('149.97')
>>> sorted([Money("100"), Money("1")])
[Money('1.00'), Money('100.00')]
```

**`return NotImplemented` vs `raise TypeError`:** inside operator methods we return `NotImplemented` for unknown types. That tells Python "ask the other object", so `3 * money` can fall back to `money.__rmul__(3)`. Python raises the standard `TypeError` only if both sides refuse. A `raise` would stop Python from trying the other side.

**`__hash__`:** defining `__eq__` removes Python's default `__hash__`, so the object can no longer go in a `set` or be a `dict` key. We hash the amount, so equal values have equal hashes.

JavaScript has no operator overloading: `a + b` on objects gives `"[object Object][object Object]"`.

---

## 3. `User` and `Expense`: `from_dict` / `to_dict`

Data enters the app as a dict (JSON body, JSON file, DB row) and leaves as a dict (JSON response). Each model converts both ways:

```
JSON / dict  ──from_dict()──▶  model object (Money, date)  ──to_dict()──▶  JSON-ready dict
```

```python
>>> e = Expense.from_dict({"user_id": 1, "category_id": 2, "amount": "250.5",
...                        "expense_date": "2026-12-14", "description": "Lunch"})
>>> e
Expense(id=None, amount=Money('250.50'), date=2026-12-14, category_id=2)
>>> e.to_dict()
{'id': None, 'user_id': 1, 'category_id': 2, 'amount': '250.50',
 'expense_date': '2026-12-14', 'description': 'Lunch'}
```

Design decisions:
- **`@classmethod`**: `from_dict` creates the object, so no object exists yet to call a normal method on. It is called on the class (`Expense.from_dict(...)`); `cls` is the class, so subclasses get their own type back.
- **`data["key"]` for required fields, `data.get("key")` for optional ones**: a missing required field raises `KeyError` right away ("fail fast") instead of creating a broken object.
- **Keyword arguments** (`cls(user_id=..., category_id=...)`): no mix-ups between `user_id` and `category_id`.
- **`id=None`**: a new object has no id until it is saved.
- **Rich types inside, strings outside**: `Money` and `date` inside the model; `to_dict` turns them back into strings because `json.dumps` cannot handle `Decimal` or `date`.
- **No validation in models**: negative amounts and invalid emails are checked by validators (Step 3). Models hold data; validators check it.

### `Expense.is_in_month(year, month)`
```python
return (self.expense_date.year, self.expense_date.month) == (year, month)
```
Tuples compare item by item, so this is one readable line. Used by reports in Step 6. Note that returning the tuple alone would be a bug: a non-empty tuple is always truthy.

---

## Try it (REPL, from the project root with `.venv` active)
```
python
>>> from app.models.money import Money
>>> from app.models.expense import Expense
>>> Money("10") * 0.5          # TypeError: float refused
>>> Expense.from_dict({"user_id": 1})   # KeyError: 'category_id'
```
`exit()` to leave. The REPL does not reload edited files: restart it after a change.

## Common mistakes
| Mistake | Result | Fix |
|---|---|---|
| `return if x == 0 : True` | `SyntaxError` | `return x == 0` |
| `__mul__` checks `isinstance(other, Money)` | `Money * 3` fails | check `(int, Decimal)` |
| `3 * money` without `__rmul__` | `TypeError` | `__rmul__ = __mul__` |
| `__eq__` without `__hash__` | `TypeError: unhashable type` in a set | add `__hash__` |
| Returning a tuple instead of comparing it | always truthy, wrong reports | compare with `==` |

## Checklist
- [x] `Money` with `Decimal`, rounding, read-only `amount`
- [x] `+`, `-`, `*`, `==`, `<` on `Money`
- [x] `User` and `Expense` with `from_dict` / `to_dict`
- [x] `Expense.is_in_month`
