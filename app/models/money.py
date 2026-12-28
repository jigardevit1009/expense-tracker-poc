"""Money: an exact amount with 2 decimal places. Never a float.

    Money("0.10") + Money("0.20") == Money("0.30")     # with floats: 0.30000000000000004
"""
from decimal import ROUND_HALF_UP, Decimal


class Money:
    """A money amount stored as Decimal, rounded to 2 decimal places (half up)."""

    def __init__(self, amount="0"):
        value = Decimal(str(amount))         # str() first, so a float never adds hidden digits
        self._amount = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @property
    def amount(self):
        """The Decimal value (read-only)."""
        return self._amount

    def __repr__(self):
        """Developer view, e.g. Money('1250.50')."""
        return f"Money('{self._amount}')"

    def __str__(self):
        """Display view with thousands separators, e.g. 1,250.50."""
        return f"{self._amount:,.2f}"

    def is_zero(self):
        """True if the amount is 0.00."""
        return self.amount == 0

    # Operator overloading: these methods make +, -, *, ==, < work on Money objects.
    # Returning NotImplemented lets Python raise a clear TypeError for unsupported types.

    def __add__(self, other):
        """Money + Money -> Money."""
        if not isinstance(other, Money):
            return NotImplemented
        return Money(self._amount + other._amount)

    def __sub__(self, other):
        """Money - Money -> Money."""
        if not isinstance(other, Money):
            return NotImplemented
        return Money(self._amount - other._amount)

    def __mul__(self, other):
        """Money * int / Decimal -> Money (floats are refused on purpose)."""
        if not isinstance(other, (int, Decimal)):
            return NotImplemented
        return Money(self._amount * other)

    # 3 * Money("10"): int can't multiply Money, so Python calls Money.__rmul__.
    # Order doesn't matter in multiplication, so reuse __mul__.
    __rmul__ = __mul__

    def __eq__(self, other):
        """Two Money objects are equal if their amounts are equal."""
        if not isinstance(other, Money):
            return NotImplemented
        return self._amount == other._amount

    def __lt__(self, other):
        """Money < Money; lets sorted() and max() work on Money."""
        if not isinstance(other, Money):
            return NotImplemented
        return self._amount < other._amount

    def __hash__(self):
        """Needed because __eq__ is defined; lets Money be a dict key or set item."""
        return hash(self._amount)
