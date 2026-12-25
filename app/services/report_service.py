"""Reports, in two versions.

1. In-memory functions (Phase 2, Step 6): work on a list of Expense objects in Python.
   Kept for the unit tests and the demo's map / filter / reduce / generator examples.
2. ReportService (Phase 5, Step 19): asks PostgreSQL for the totals (GROUP BY, SUM).
   This is what the API uses.
"""
from collections import defaultdict
from decimal import Decimal
from functools import reduce

from minihttp.errors import ValidationError

from app.models.money import Money

ZERO = Decimal("0.00")      # start value for sums, so totals stay Decimal (never float)


# ---------- 1. In-memory reports (Step 6) ----------

def total(expenses):
    """Sum of all expense amounts (reduce, like Array.reduce in JS)."""
    return reduce(lambda acc, e: acc + e.amount, expenses, Money("0"))


def total_by_category(expenses):
    """{category_id: Money} for every category that has expenses."""
    totals = defaultdict(Money)            # a missing key starts at Money("0")
    for e in expenses:
        totals[e.category_id] += e.amount
    return dict(totals)


def monthly_total(expenses, year, month):
    """Sum of the expenses in one month."""
    return total(e for e in expenses if e.is_in_month(year, month))


def expenses_in_month(expenses, year, month):
    """Yield only the expenses in the given month (a generator: one item at a time)."""
    for e in expenses:
        if e.is_in_month(year, month):
            yield e


def top_expenses(expenses, n=5):
    """The n biggest expenses, biggest first."""
    return sorted(expenses, key=lambda e: e.amount, reverse=True)[:n]


def expenses_above(expenses, limit):
    """The expenses whose amount is greater than `limit` (filter, like Array.filter in JS)."""
    return list(filter(lambda e: e.amount > limit, expenses))


# ---------- 2. Database reports used by the API (Step 19) ----------

class ReportService:
    """Report use cases. Checks the input, asks the report store, shapes the result."""

    def __init__(self, report_store, user_store):
        self.report_store = report_store
        self.user_store = user_store

    def category_expenses(self, user_id, date_from=None, date_to=None):
        """Totals per category (all of the user's categories) + the grand total."""
        self._check(user_id, date_from, date_to)
        rows = self.report_store.category_totals(user_id, date_from, date_to)
        return {
            "user_id": user_id, "from": date_from, "to": date_to,
            "categories": rows,
            "total": sum((r["total"] for r in rows), ZERO),
        }

    def monthly_expenses(self, user_id, year):
        """Expenses per month for all 12 months of `year`."""
        return self._monthly("expenses", "expense_date", user_id, year)

    def monthly_income(self, user_id, year):
        """Income per month for all 12 months of `year`."""
        return self._monthly("incomes", "income_date", user_id, year)

    def balance(self, user_id, date_from=None, date_to=None):
        """Income, expense and balance (income - expense) for an optional date range."""
        self._check(user_id, date_from, date_to)
        income = self.report_store.total_amount("incomes", "income_date", user_id, date_from, date_to)
        expense = self.report_store.total_amount("expenses", "expense_date", user_id, date_from, date_to)
        return {"user_id": user_id, "from": date_from, "to": date_to,
                "income": income, "expense": expense, "balance": income - expense}

    def _monthly(self, table, date_column, user_id, year):
        """12 rows (one per month); SQL returns only months with data, Python fills the rest."""
        self._check(user_id)
        rows = self.report_store.monthly_totals(table, date_column, user_id, year)
        found = {r["month"]: r for r in rows}           # {10: row, 11: row, ...}
        months = [
            {"month": m,
             "count": found[m]["count"] if m in found else 0,
             "total": found[m]["total"] if m in found else ZERO}
            for m in range(1, 13)
        ]
        return {"user_id": user_id, "year": year, "months": months,
                "total": sum((m["total"] for m in months), ZERO)}

    def _check(self, user_id, date_from=None, date_to=None):
        """404 if the user does not exist; 400 if the date range is backwards."""
        self.user_store.find_by_id(user_id)
        if date_from and date_to and date_from > date_to:
            raise ValidationError("'from' must be on or before 'to'")
