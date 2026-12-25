"""Read-only SQL reports: totals per category, per month, and income/expense sums.

PostgreSQL does the maths (GROUP BY, SUM, COUNT) and sends back only the results.
"""
from datetime import date

from psycopg import sql

from app.database.connection import get_transaction


class ReportRepository:
    """Report queries. Not a BaseRepository: there is no single table to CRUD."""

    def category_totals(self, user_id, date_from=None, date_to=None):
        """One row per category of the user (even with no expenses), biggest total first.

        LEFT JOIN keeps categories with no expenses (COALESCE turns their NULL sum into 0).
        The date filter is in ON, not WHERE; in WHERE it would drop those empty categories.
        """
        join_conditions = ["e.category_id = c.id"]   # fixed text written by us
        params = []
        if date_from is not None:
            join_conditions.append("e.expense_date >= %s")
            params.append(date_from)
        if date_to is not None:
            join_conditions.append("e.expense_date <= %s")
            params.append(date_to)
        # The f-string only joins our fixed text; the dates and user id are %s parameters.
        query = f"""
            SELECT c.id AS category_id, c.name AS category,
                   COUNT(e.id) AS count,
                   COALESCE(SUM(e.amount), 0)::NUMERIC(12,2) AS total
            FROM categories c
            LEFT JOIN expenses e ON {" AND ".join(join_conditions)}
            WHERE c.user_id = %s
            GROUP BY c.id, c.name
            ORDER BY total DESC, c.name
        """
        with get_transaction() as cur:
            # Parameter order = placeholder order in the text: the ON dates first, then user_id.
            return cur.execute(query, [*params, user_id]).fetchall()

    def monthly_totals(self, table, date_column, user_id, year):
        """Only the months that have rows: [{"month": 10, "count": 5, "total": Decimal}, ...].

        `table` / `date_column` is ("expenses", "expense_date") or ("incomes", "income_date").
        The year is a date range, so the (user_id, date) index can be used.
        """
        query = sql.SQL("""
            SELECT EXTRACT(MONTH FROM {date})::int AS month,
                   COUNT(*) AS count,
                   SUM(amount) AS total
            FROM {table}
            WHERE user_id = %s AND {date} >= %s AND {date} < %s
            GROUP BY month
            ORDER BY month
        """).format(table=sql.Identifier(table), date=sql.Identifier(date_column))
        with get_transaction() as cur:
            return cur.execute(query, (user_id, date(year, 1, 1), date(year + 1, 1, 1))).fetchall()

    def total_amount(self, table, date_column, user_id, date_from=None, date_to=None):
        """SUM(amount) of one user's rows in `table` (incomes or expenses), optional date range."""
        conditions = [sql.SQL("user_id = %s")]
        params = [user_id]
        if date_from is not None:
            conditions.append(sql.SQL("{} >= %s").format(sql.Identifier(date_column)))
            params.append(date_from)
        if date_to is not None:
            conditions.append(sql.SQL("{} <= %s").format(sql.Identifier(date_column)))
            params.append(date_to)
        query = sql.SQL("SELECT COALESCE(SUM(amount), 0)::NUMERIC(12,2) AS total FROM {} WHERE {}").format(
            sql.Identifier(table), sql.SQL(" AND ").join(conditions))
        with get_transaction() as cur:
            return cur.execute(query, params).fetchone()["total"]
