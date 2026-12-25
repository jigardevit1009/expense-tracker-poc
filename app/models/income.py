"""The Income model: money received by a user (salary, freelance...) on one date."""
from datetime import date

from app.models.money import Money


class Income:
    """Money received by a user (salary, freelance...) on one date."""

    def __init__(self, user_id, source, amount, income_date, description=None, id=None):
        self.id = id
        self.user_id = user_id
        self.source = source
        self.amount = amount                # a Money object
        self.income_date = income_date      # a datetime.date object
        self.description = description

    @classmethod
    def from_dict(cls, data):
        """Build from JSON-style data: amount as text/number, date as 'YYYY-MM-DD'."""
        return cls(
            user_id=data["user_id"],
            source=data["source"],
            amount=Money(data["amount"]),
            income_date=date.fromisoformat(data["income_date"]),
            description=data.get("description"),
            id=data.get("id"),
        )

    @classmethod
    def from_row(cls, row):
        """Build from a database row (dict). Dates and amounts are already real types."""
        return cls(
            user_id=row["user_id"],
            source=row["source"],
            amount=Money(row["amount"]),
            income_date=row["income_date"],
            description=row["description"],
            id=row["id"],
        )

    def to_dict(self):
        """JSON-ready dict: the amount as an exact string ("250.50"), the date as 'YYYY-MM-DD'."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "source": self.source,
            "amount": str(self.amount.amount),
            "income_date": self.income_date.isoformat(),
            "description": self.description,
        }

    def __repr__(self):
        return f"Income(id={self.id!r}, source={self.source!r}, amount={self.amount!r}, date={self.income_date})"
