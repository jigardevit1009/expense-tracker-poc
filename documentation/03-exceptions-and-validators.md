# 03 - Custom Exceptions and Validators

Bad input is rejected early with clear, consistent errors. Each error type carries its own HTTP status code, so the API (Phase 3) can turn any error into the right JSON response with one `except`.

Files: [app/core/errors.py](../app/core/errors.py), [app/validators/expense_validator.py](../app/validators/expense_validator.py), [app/validators/user_validator.py](../app/validators/user_validator.py)

Python topics covered: `raise` / `try` / `except`, exception inheritance, class attributes, `super().__init__()`, polymorphism, `@staticmethod`, regex (`re`), `Decimal` parsing, `datetime.date`, `is None`.

---

## 1. Errors: Python vs JavaScript

| JavaScript | Python |
|---|---|
| `throw new Error("msg")` | `raise Exception("msg")` |
| `try { } catch (e) { }` | `try:` / `except Exception as e:` |
| `class NotFound extends Error` | `class NotFoundError(AppError):` |
| `if (e instanceof NotFound)` | `except NotFoundError:` (matched by type) |

## 2. The error hierarchy

```
Exception
└── AppError               500  internal_error
    ├── ValidationError    400  validation_error
    ├── UnauthorizedError  401  unauthorized
    ├── NotFoundError      404  not_found
    └── ConflictError      409  conflict
```

```python
class AppError(Exception):
    status_code = 500
    error_code = "internal_error"

    def __init__(self, message, details=None):
        super().__init__(message)
        self.message = message
        self.details = details or {}

    def to_dict(self):
        ...

class NotFoundError(AppError):
    status_code = 404
    error_code = "not_found"
```

Design decisions:
- **One `except AppError` catches every subclass**, because a `NotFoundError` *is an* `AppError`.
- **Polymorphism:** `e.status_code` is looked up on the object's own class first, so the same line gives 404, 400 or 409. Subclasses only override two **class attributes**; they need no methods.
- **Same JSON shape for every error:**
  ```json
  {"error": "validation_error", "message": "Invalid expense data",
   "details": {"amount": "must be greater than 0"}}
  ```
- **`details=None` + `details or {}`**, never `details={}`: a default value is created once, when the `def` line runs, so a `{}` default would be shared by every error.
- **Lives in `app/core/`**: the central error handler (Phase 3) is in `core/`, and `core/` never imports from the rest of `app/`.

## 3. Validators

A validator checks the incoming dict **before** a model is built:
```
dict → ExpenseValidator.validate(data) → Expense.from_dict(data)
```
It **collects every problem** and raises one `ValidationError` at the end, so the client can fix everything in one go.

### `ExpenseValidator`
| Field | Rule |
|---|---|
| `user_id`, `category_id` | positive integer (`True`/`False` rejected) |
| `amount` | a number, > 0, ≤ 9999999999.99 (fits `NUMERIC(12,2)`), no `NaN`/`Infinity` |
| `expense_date` | `YYYY-MM-DD`, a real date, not in the future |
| `description` | optional; text, at most 255 characters |

### `UserValidator`
| Field | Rule |
|---|---|
| `name` | required text, not blank, at most 100 characters |
| `email` | required text, at most 255 characters, matches the email regex |

### Python details worth knowing
- **`@staticmethod`**: a function grouped under a class, with no `self` or `cls`. Validators hold no data, so they need no object: `ExpenseValidator.validate(data)`.
  | | First parameter | Example |
  |---|---|---|
  | normal method | `self` | `e.is_in_month(2026, 12)` |
  | `@classmethod` | `cls` | `Expense.from_dict(d)` |
  | `@staticmethod` | none | `UserValidator.is_valid_email(s)` |
- **`bool` is a subclass of `int`**: `isinstance(True, int)` is `True`, so bools are rejected explicitly before the int check.
- **`Decimal("NaN")` is a valid Decimal**: `amount.is_finite()` rejects it; comparing `NaN <= 0` would crash.
- **Helpers return `None` instead of raising** (`_parse_amount`, `_parse_date`), so `validate` can record a message and keep checking other fields.
- **Short-circuit `or`**: `not isinstance(name, str) or not name.strip()` never calls `.strip()` on `None`, like `||` in JS.
- **`if` vs `elif`**: a separate `if` after a failed check still runs and can crash on `None`. Use `elif` for checks that depend on the earlier ones.

### Regex
```python
EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
EMAIL_PATTERN.fullmatch(email) is not None
```
- `r"..."`: raw string; backslashes reach the regex engine unchanged.
- `re.compile`: built once when the module loads, like a `const` regex at the top of a JS file.
- `fullmatch`: the **whole** string must match (like `^...$`). `match` only checks the start.

---

## Try it
```python
from app.validators.expense_validator import ExpenseValidator
from app.core.errors import ValidationError
try:
    ExpenseValidator.validate({"user_id": True, "amount": "-5", "expense_date": "2027-01-01"})
except ValidationError as e:
    print(e.status_code, e.to_dict())
```

## Common mistakes
| Mistake | Result | Fix |
|---|---|---|
| `class NotFoundError(Exception)` | no `to_dict`; `except AppError` never catches it (404 becomes 500) | inherit from `AppError` |
| `{"error": {self.error_code}}` | the value becomes a **set**; `json.dumps` fails | `{"error": self.error_code}` |
| Re-importing after an edit in the same REPL | old code still runs | `exit()` and start the REPL again |
| Pasting `>>>` / `...` prompts | `IndentationError` | paste only the code |
| `is_valid_email(email)` inside the class | `NameError` | `UserValidator.is_valid_email(email)` |
| Calling the check but ignoring the result | invalid data passes | `elif not ...: errors[...] = ...` |
| `if` instead of `elif` after a `None` check | `AttributeError` on `None` | `elif` |
| Forgetting `raise` at the end | every input is "valid" | `if errors: raise ValidationError(...)` |
| Copy-pasted message ("Invalid expense data" in the user validator) | misleading API errors | check messages after copying |
