# Step 15: Connection pool and transactions

**Phase 4, PostgreSQL.** Files: `app/database/connection.py` (`open_pool`, `close_pool`, `get_transaction`), `app/database/transaction_demo.py` (live rollback proof).

## Why a pool
Opening a PostgreSQL connection is slow (network handshake + login). The server handles many requests in parallel, so a pool opens a few connections once and lends them out.
```
request 1 ──borrow──▶ [conn A] ──return──▶ pool
request 2 ──borrow──▶ [conn B] ──return──▶ pool     (min 1, max 5 connections)
```
A 6th simultaneous request waits until a connection is returned.

## Why transactions
All statements in a transaction are saved together, or none are. If anything fails halfway, everything already done in that transaction is undone.

## Node vs Python
| Node + `mysql2` | Python (this project) |
|---|---|
| `mysql.createPool({...})` | `open_pool()` (startup) |
| `pool.end()` | `close_pool()` (shutdown) |
| `getConnection` + `beginTransaction` + `try { commit } catch { rollback; throw } finally { release }` | `with get_transaction() as cur:` |
| `result.insertId` | `INSERT ... RETURNING id` |

## `get_transaction()`: a home-made context manager
```python
@contextmanager
def get_transaction():
    if _pool is None:
        raise RuntimeError("Connection pool is not open. Call open_pool() first.")
    with _pool.connection() as conn:      # A. borrow a connection
        cur = conn.cursor()
        try:
            yield cur                     # B. pause: the caller's `with` block runs here
            conn.commit()                 # C. block finished normally → COMMIT
        except Exception:
            conn.rollback()               # D. block raised → ROLLBACK
            logger.warning("Transaction rolled back")
            raise                         #    …and pass the error on
        finally:
            cur.close()                   # E. always; leaving the outer `with` returns the connection
```
Order: success = A → B → (your block) → C → E. Error = A → B → (your block fails) → D → E → error continues to the caller.

- `yield` splits the function into "before your block" and "after your block". It's the same `yield` as the generators in Step 7, paused only once. JS analogy: a `withTransaction(callback)` function, where `yield` is the place the callback runs.
- **Why re-`raise`:** without it the error is swallowed, the caller continues as if the save worked, and the API would answer 201 for data that was rolled back. Rule: catch to clean up → always re-raise.
- `global _pool` is needed to **assign** a module-level variable inside a function; reading it doesn't need `global`. The `_` prefix means "private to this module".
- `open=True` connects at startup, so a wrong password fails immediately, not on the first request.
- psycopg converts `Decimal` → `NUMERIC` and `date` → `DATE` automatically.

## The demo: `python -m app.database.transaction_demo`
| Part | What happens | Count after |
|---|---|---|
| Before | — | 18 |
| 1 | Valid insert → **commit** | 19 |
| 2 | Valid insert, then an insert with category 99 → `ForeignKeyViolation` → **rollback of both** | 19 |
| 3 | Valid insert, then `raise ValueError("Changed my mind")` → **rollback** (any exception, not only DB errors) | 19 |
| Cleanup | Delete the part-1 row | 18 |

## Ids have gaps (and that's correct)
Two runs gave ids 30, 31, (32), 33 and then 34, 35, (36), 37. Rolled-back ids are never reused: `BIGSERIAL` takes ids from a **sequence**, and sequences are never rolled back (otherwise parallel transactions could get the same id). Ids are **unique, not continuous**: never use them to count rows. MySQL `AUTO_INCREMENT` behaves the same. Re-running `schema.sql` + `seed.sql` resets them.

## Common mistakes
| Mistake | Problem | Fix |
|---|---|---|
| Catching an error to roll back, without re-raising | The caller thinks the save worked (silent data loss) | `raise` after cleanup |
| `_pool = ...` inside a function without `global _pool` | Creates a local variable; the module's `_pool` stays `None` | `global _pool` |
| Calling `get_transaction()` before `open_pool()` | No pool to borrow from | `RuntimeError` with a clear message; open the pool at startup |
| Treating id gaps as a bug | Sequences never roll back | Count rows with `COUNT(*)` |
