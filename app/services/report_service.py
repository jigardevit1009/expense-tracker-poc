from collections import defaultdict
from decimal import Decimal
from functools import reduce

from app.core.errors import ValidationError
from app.models.money import Money


def total(expenses):
    """Sum of all expense amounts."""
    return reduce(lambda acc, e: acc + e.amount, expenses, Money("0"))


def total_by_category(expenses):
    """{category_id: Money} for every category that has expenses."""
    totals = defaultdict(Money)
    for e in expenses:
        totals[e.category_id] += e.amount
    return dict(totals)


def monthly_total(expenses, year, month):
    """Sum of the expenses in one month."""
    return total(e for e in expenses if e.is_in_month(year, month))

def expenses_in_month(expenses, year, month):
    """Yield only the expenses in the given month."""
    for e in expenses:
        if e.is_in_month(year, month) :
            yield e


def top_expenses(expenses, n=5):
    """The n biggest expenses, biggest first."""
    return sorted(expenses, key=lambda e: e.amount, reverse=True)[:n]

def expenses_above(expenses, limit):
    """The expenses whose amount is greater than limit"""
    return list(filter(lambda e: e.amount > limit, expenses))


ZERO = Decimal("0.00")


class ReportService:
    """Reports from the database (SQL). The functions above are the Step 6 in-memory version."""

    def __init__(self, report_store, user_store):
        self.report_store = report_store
        self.user_store = user_store

    def category_expenses(self, user_id, date_from=None, date_to=None):
        self._check(user_id, date_from, date_to)
        rows = self.report_store.category_totals(user_id, date_from, date_to)
        return {
            "user_id": user_id, "from": date_from, "to": date_to,
            "categories": rows,
            "total": sum((r["total"] for r in rows), ZERO),
        }

    def monthly_expenses(self, user_id, year):
        return self._monthly("expenses", "expense_date", user_id, year)

    def monthly_income(self, user_id, year):
        return self._monthly("incomes", "income_date", user_id, year)

    def _monthly(self, table, date_column, user_id, year):
        """12 rows (one per month); SQL returns only months with data, Python fills the rest."""
        self._check(user_id)
        rows = self.report_store.monthly_totals(table, date_column, user_id, year)
        found = {r["month"]: r for r in rows}
        months = [
            {"month": m,
             "count": found[m]["count"] if m in found else 0,
             "total": found[m]["total"] if m in found else ZERO}
            for m in range(1, 13)
        ]
        return {"user_id": user_id, "year": year, "months": months,
                "total": sum((m["total"] for m in months), ZERO)}

    def balance(self, user_id, date_from=None, date_to=None):
        self._check(user_id, date_from, date_to)
        income = self.report_store.total_amount("incomes", "income_date", user_id, date_from, date_to)
        expense = self.report_store.total_amount("expenses", "expense_date", user_id, date_from, date_to)
        return {"user_id": user_id, "from": date_from, "to": date_to,
                "income": income, "expense": expense, "balance": income - expense}

    def _check(self, user_id, date_from=None, date_to=None):
        """404 if the user does not exist; 400 if the date range is backwards."""
        self.user_store.find_by_id(user_id)
        if date_from and date_to and date_from > date_to:
            raise ValidationError("'from' must be on or before 'to'")