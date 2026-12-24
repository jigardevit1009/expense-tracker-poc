# 05 - Logging and Decorators

Every important action is logged to the console and to `logs/app.log`, and any function can be timed by adding one line (`@log_execution_time`) without changing its code.

Files: [app/utils/logger.py](../app/utils/logger.py), [app/utils/decorators.py](../app/utils/decorators.py), used in [app/database/file_store.py](../app/database/file_store.py)

Python topics covered: the `logging` module, `__name__`, functions as values, closures, `*args` / `**kwargs`, decorators, `functools.wraps`, `try` / `finally`, `time.perf_counter`.

---

## 1. Logging

| Node.js (winston / pino) | Python (`logging`, built in) |
|---|---|
| `logger.info/warn/error()` | `logger.info/warning/error()` |
| transports | handlers: `StreamHandler` (console), `FileHandler` (file) |
| `format.printf(...)` | `logging.Formatter(...)` |
| `logger.child({ module })` | `logging.getLogger(__name__)` |

Levels: `DEBUG` < `INFO` < `WARNING` < `ERROR` < `CRITICAL`. With level `INFO`, `DEBUG` lines are hidden.

Output format:
```
2026-12-21 10:15:02,114 | INFO     | app.database.file_store | Created expense 2
2026-12-21 10:15:02,115 | INFO     | app.utils.decorators    | FileExpenseStore.create took 1.31 ms
```

Rules we follow:
- **`setup_logging()` runs once, at app start** (`app/main.py`). Library modules never configure logging; they only use it. A guard (`if root.handlers: return`) prevents duplicate lines.
- **Each module:** `logger = logging.getLogger(__name__)`. `__name__` is the module path, so each line shows where it came from.
- **`logger.info("Created %s", id)`, not f-strings**: the text is built only if the line will be shown.
- **`encoding="utf-8"`** for the log file (Windows).

## 2. Decorators

Functions are values: they can be stored, passed and returned. A decorator takes a function and returns a new function that wraps it.

```python
@log_execution_time
def create(self, expense):
    ...
# is exactly:
create = log_execution_time(create)
```

```python
def log_execution_time(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed_ms = (time.perf_counter() - start) * 1000
            logger.info("%s took %.2f ms", func.__qualname__, elapsed_ms)
    return wrapper
```

| Piece | Why |
|---|---|
| `wrapper` uses `func` after the outer function returned | **closure**, same as JS |
| `*args, **kwargs` | accepts any arguments, so one decorator works on every function (JS: `...args`) |
| `try` / `finally` | the time is logged even if the function raises |
| `@functools.wraps(func)` | keeps the original name and docstring; without it every function shows as `wrapper` |
| `func.__qualname__` | name with class, e.g. `FileExpenseStore.create` |

Node.js comparison: a higher-order wrapper function, or Express middleware wrapping a handler. The router (`@route("GET", "/api/expenses")`) uses the same idea.

## Common mistakes
| Mistake | Result | Fix |
|---|---|---|
| `setup_logging()` inside a library module | importing the module changes app-wide logging | call it once in `main.py` |
| Calling `setup_logging()` twice without a guard | every line printed twice | `if root.handlers: return` |
| Editor shows an empty log file | tab opened before writing | close and reopen, or "File: Revert File" |
| Imports mixed in the middle of the file | hard to read | stdlib → third-party → project, at the top |
| Missing `functools.wraps` | logs and tracebacks show `wrapper` | always add it |
