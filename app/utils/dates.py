"""Date helpers shared by routes and repositories."""
from datetime import date

from minihttp.errors import ValidationError


def parse_month(value):
    """Query value '2026-12' -> (2026, 12). Missing -> (None, None). Bad -> 400."""
    if value is None:
        return None, None
    try:
        first_day = date.fromisoformat(value + "-01")
    except ValueError:
        raise ValidationError("Query parameter 'month' must look like 2026-12")
    return first_day.year, first_day.month


def month_range(year, month):
    """(first day of the month, first day of the next month), for index-friendly SQL ranges.

    Used as: date_column >= first_day AND date_column < next_month
    """
    first_day = date(year, month, 1)
    next_month = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
    return first_day, next_month
