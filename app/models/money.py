from decimal import Decimal, ROUND_HALF_UP


class Money:
    """A money amount stored as Decimal, rounded to 2 decimal places."""

    def __init__(self, amount="0"):
        value = Decimal(str(amount))
        self._amount = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @property
    def amount(self):
        return self._amount

    def __repr__(self):
        return f"Money('{self._amount}')"

    def __str__(self):
        return f"{self._amount:,.2f}"

    def is_zero(self):
        return  self.amount == 0

    def __add__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return Money(self._amount + other._amount)

    def __sub__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return Money(self._amount - other._amount)

    def __mul__(self, other):
        if not isinstance(other, (int, Decimal)):
            return NotImplemented
        return Money(self._amount * other)

    __rmul__ = __mul__

    def __eq__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return self._amount == other._amount

    def __lt__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return self._amount < other._amount

    def __hash__(self):
        return hash(self._amount)