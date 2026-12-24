from datetime import date

from app.models.money import Money


class Expense:
    """One money spend by a user, in one category, on one date."""

    def __init__(self, user_id, category_id, amount, expense_date, description=None, id=None):
        self.id = id
        self.user_id = user_id
        self.category_id = category_id
        self.amount = amount                # a Money object
        self.expense_date = expense_date    # a datetime.date object
        self.description = description

    @classmethod
    def from_dict(cls, data):
        return cls(
            user_id=data["user_id"],
            category_id=data["category_id"],
            amount=Money(data["amount"]),
            expense_date=date.fromisoformat(data["expense_date"]),
            description=data.get("description"),
            id=data.get("id"),
        )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "category_id": self.category_id,
            "amount": str(self.amount.amount),
            "expense_date": self.expense_date.isoformat(),
            "description": self.description,
        }

    @classmethod
    def from_row(cls, row):
        """Build an Expense from a database row (dict). Dates and amounts are already real types."""
        return cls(
            user_id=row["user_id"],
            category_id=row["category_id"],
            amount=Money(row["amount"]),
            expense_date=row["expense_date"],
            description=row["description"],
            id=row["id"],
        )

    def is_in_month(self,year,month):
        return (self.expense_date.year, self.expense_date.month) == (year, month)

    def __repr__(self):
        return (f"Expense(id={self.id!r}, amount={self.amount!r}, "
                f"date={self.expense_date}, category_id={self.category_id!r})")