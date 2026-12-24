"""Transaction demo: commit on success, rollback on error.

Run from the project root:  python -m app.database.transaction_demo
"""
from datetime import date
from decimal import Decimal

from app.database.connection import close_pool, get_transaction, open_pool
from app.utils.logger import setup_logging

INSERT_SQL = (
    "INSERT INTO expenses (user_id, category_id, amount, description, expense_date) "
    "VALUES (%s, %s, %s, %s, %s) RETURNING id"
)


def count_expenses():
    with get_transaction() as cur:
        return cur.execute("SELECT COUNT(*) AS n FROM expenses").fetchone()["n"]


def main():
    setup_logging()
    open_pool()
    try:
        print("Expenses before:", count_expenses())

        # 1. Everything succeeds -> COMMIT
        with get_transaction() as cur:
            row = cur.execute(INSERT_SQL, (1, 1, Decimal("99.00"), "Commit test", date(2026, 12, 24))).fetchone()
        new_id = row["id"]
        print(f"\n1. Inserted id {new_id} and committed. Count:", count_expenses())

        # 2. First insert works, second fails -> ROLLBACK of both
        try:
            with get_transaction() as cur:
                row = cur.execute(INSERT_SQL, (1, 1, Decimal("55.00"), "Rollback test", date(2026, 12, 24))).fetchone()
                print(f"\n2. Inserted id {row['id']} inside the transaction... now forcing an error")
                cur.execute(INSERT_SQL, (1, 99, Decimal("10.00"), "Bad category", date(2026, 12, 24)))
        except Exception as e:
            print("   Error:", type(e).__name__)
        print("   Count after rollback:", count_expenses())

        # 3. Valid insert, then a plain Python error -> ROLLBACK (any exception, not only DB errors)
        try:
            with get_transaction() as cur:
                row = cur.execute(INSERT_SQL, (1, 1, Decimal("77.00"), "Python error test", date(2026, 12, 24))).fetchone()
                print(f"\n3. Inserted id {row['id']} (valid data)... now raising ValueError")
                raise ValueError("Changed my mind")
        except ValueError as e:
            print("   Error:", e)
        print("   Count after rollback:", count_expenses())

        # Clean up the commit test, so the demo data stays the same
        with get_transaction() as cur:
            cur.execute("DELETE FROM expenses WHERE id = %s", (new_id,))
        print("\nCleanup done. Count:", count_expenses())
    finally:
        close_pool()


if __name__ == "__main__":
    main()