"""SQL access for the `expenses` table: generic CRUD from BaseRepository + filtered paging."""
from app.database.repositories.base_repository import BaseRepository
from app.models.expense import Expense
from app.utils.dates import month_range


class ExpenseRepository(BaseRepository):
    """Expenses: CRUD is inherited; find_page adds the list filters."""

    table = "expenses"
    columns = ("user_id", "category_id", "amount", "description", "expense_date")
    model = Expense
    label = "Expense"

    def to_values(self, expense):
        """Values for `columns`, in the same order."""
        return (
            expense.user_id,
            expense.category_id,
            expense.amount.amount,     # Money -> Decimal, which psycopg understands
            expense.description,
            expense.expense_date,
        )

    def find_page(self, user_id=None, category_id=None, year=None, month=None,
                  min_amount=None, page=1, size=20):
        """Filter, sort (newest first) and page in SQL. Returns (expenses, total).

        Every filter is optional. The month is a date range, so the
        (user_id, expense_date) index can be used.
        """
        conditions = []
        params = []
        if user_id is not None:
            conditions.append("user_id = %s")
            params.append(user_id)
        if category_id is not None:
            conditions.append("category_id = %s")
            params.append(category_id)
        if year is not None:
            conditions.append("expense_date >= %s AND expense_date < %s")
            params.extend(month_range(year, month))
        if min_amount is not None:
            conditions.append("amount >= %s")
            params.append(min_amount)
        return self._find_page(conditions, params, "expense_date DESC, id DESC", page, size)
