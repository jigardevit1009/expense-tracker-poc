# Step 14: Queries from Python with psycopg, and the SQL injection demo

**Phase 4, PostgreSQL.** Files: `app/database/connection.py` (`get_connection`), `app/database/sql_injection_demo.py` (live demo script).

## psycopg vs mysql2
| Node + `mysql2` | Python + `psycopg` (v3) |
|---|---|
| `mysql.createConnection({...})` | `psycopg.connect(host=..., dbname=..., ...)` |
| `const [rows] = await conn.query(sql, [email])` | `rows = conn.execute(sql, (email,)).fetchall()` |
| Placeholder `?` | Placeholder `%s` (for every type) |
| Rows as objects | Rows as dicts with `row_factory=dict_row` (tuples by default) |
| `DECIMAL` arrives as a string | `NUMERIC` arrives as `Decimal`; `DATE` as `datetime.date` |

## `connection.py`
```python
def get_connection():
    return psycopg.connect(**connection_info(), row_factory=dict_row)
```
- `**connection_info()` unpacks a dict into keyword arguments (`host=..., port=..., ...`), built from `settings` (Step 13).
- `with get_connection() as conn:` commits on success, rolls back on error, and closes the connection at the end of the block.
- `.fetchall()` returns a list (`[]` if no rows); `.fetchone()` returns one row or `None`.

## Parameters must be a sequence
| You write | Python sees | Result |
|---|---|---|
| `(email,)` | tuple of 1 item | ✅ |
| `[email]` | list of 1 item | ✅ |
| `(email)` | just a string (brackets only group) | ❌ `TypeError: query parameters should be a sequence or a mapping, got str` |
| `(user_id, month)` | tuple of 2 items | ✅ |

The comma makes a tuple, not the brackets.

## The SQL injection demo
Run: `python -m app.database.sql_injection_demo`. Attack input: `x' OR '1'='1`.

| # | Version | What PostgreSQL receives | Result |
|---|---|---|---|
| 1 | Safe, normal email | SQL with `%s` + value `ravi@example.com` | Ravi |
| 2 | **Unsafe** (f-string) | One string: `... WHERE email = 'x' OR '1'='1'` | **Every user leaked** |
| 3 | Safe, attack | SQL with `%s` + value `x' OR '1'='1` | `[]` |
| 4 | Safe text search `groc` | `... description ILIKE %s` + value `%groc%` | Expenses 2, 7, 12, 16 |
| 5 | Safe text search, attack | value `%x' OR '1'='1%` | `[]` |

**Why the safe version can't be attacked:** psycopg sends the SQL and the values separately. PostgreSQL parses the SQL first, so the query's shape is fixed before the value arrives. The value is only ever compared as data; its quotes and `OR` are plain characters.

**Rule for the whole project:** SQL text is always fixed in the code. User input goes only into values (`%s`). Never build SQL with f-strings, `+` or `.format()`.

## `ILIKE` and wildcards
- `ILIKE` = `LIKE` ignoring upper/lower case. Without wildcards it means "equals": `'Groceries' ILIKE 'groc'` is false.
- `%` = any characters. "Contains" = `'%groc%'`.
- The `%` signs go in the **value** (`f"%{text}%"`), not in the SQL. Putting `'%{text}%'` into the SQL with an f-string is SQL injection again.

## Common mistakes (from this step)
| Mistake | Problem | Fix |
|---|---|---|
| `ILIKE %s` with value `"groc"` | Exact match only, finds nothing | Value `f"%{text}%"` |
| `conn.execute(sql, (email))` | A string, not a tuple → `TypeError` | `(email,)` |
| `f"... ILIKE '%{text}%'"` | SQL injection | `ILIKE %s` + value `f"%{text}%"` |
