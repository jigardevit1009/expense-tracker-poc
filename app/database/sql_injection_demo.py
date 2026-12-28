"""SQL injection demo: the same search written the wrong way and the right way.

Run from the project root:  python -m app.database.sql_injection_demo
"""
from app.database.connection import get_connection

ATTACK = "x' OR '1'='1"


def find_user_unsafe(conn, email):
    """WRONG: the input is glued into the SQL text, so it can change the query. Never do this."""
    sql = f"SELECT id, name, email FROM users WHERE email = '{email}'"
    print("   SQL sent :", sql)
    return conn.execute(sql).fetchall()


def find_user_safe(conn, email):
    """RIGHT: the SQL has a %s placeholder; the value travels separately and is never run as SQL."""
    sql = "SELECT id, name, email FROM users WHERE email = %s"
    print("   SQL sent :", sql)
    print("   value    :", repr(email))
    return conn.execute(sql, (email,)).fetchall()


def search_expenses_safe(conn, text):
    """Safe partial search: the % wildcards go into the value, not into the SQL text."""
    sql = "SELECT id, description, amount FROM expenses WHERE description ILIKE %s ORDER BY id"
    print("   SQL sent :", sql)
    pattern = f"%{text}%"
    print("   value    :", repr(pattern))
    return conn.execute(sql, (pattern,)).fetchall()


def main():
    with get_connection() as conn:
        print("1. Normal search (safe)")
        print("   result   :", find_user_safe(conn, "ravi@example.com"))

        print("\n2. Attack (UNSAFE)")
        print("   result   :", find_user_unsafe(conn, ATTACK))

        print("\n3. Attack (SAFE)")
        print("   result   :", find_user_safe(conn, ATTACK))

        print("\n4. Text search (safe)")
        print("   result   :", search_expenses_safe(conn, "groc"))

        print("\n5. Text search with the attack (safe)")
        print("   result   :", search_expenses_safe(conn, ATTACK))


if __name__ == "__main__":
    main()