from collections import defaultdict
from functools import reduce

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