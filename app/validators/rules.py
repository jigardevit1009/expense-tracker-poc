"""Small shared checks used by several validators (one place, no copies)."""
from datetime import date
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

MAX_AMOUNT = Decimal("9999999999.99")   # the largest value that fits NUMERIC(12,2)
MAX_DESCRIPTION = 255                   # VARCHAR(255) in schema.sql


def is_positive_int(value):
    """True for 1, 2, 3... False for 0, negatives, text, floats and True/False.

    bool is checked first because in Python True is an int (True == 1).
    """
    return not isinstance(value, bool) and isinstance(value, int) and value > 0


def parse_amount(value):
    """'250.50', 250.5 or 250 -> Decimal('250.50'). Anything else (text, NaN, Infinity) -> None.

    Rounded to 2 places like Money does, so validators check the value that will be saved.
    """
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        return None
    try:
        amount = Decimal(str(value))
        if not amount.is_finite():
            return None
        return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except InvalidOperation:        # not a number, or too many digits to round
        return None


def parse_date(value):
    """'2026-12-31' -> date(2026, 12, 31). Not text, or not a real date -> None."""
    if not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None
