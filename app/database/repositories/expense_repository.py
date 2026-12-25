from datetime import date

from app.database.repositories.base_repository import BaseRepository
from app.models.expense import Expense


class ExpenseRepository(BaseRepository):
    table = "expenses"
    columns = ("user_id", "category_id", "amount", "description", "expense_date")
    model = Expense
    label = "Expense"

    def to_values(self, expense):
        return (
            expense.user_id,
            expense.category_id,
            expense.amount.amount,     # Money -> Decimal, which psycopg understands
            expense.description,
            expense.expense_date,
        )

    def find_page(self, user_id=None, category_id=None, year=None, month=None,
                  min_amount=None, page=1, size=20):
        """Filter, sort and page in SQL. Returns (expenses, total)."""
        conditions = []
        params = []
        if user_id is not None:
            conditions.append("user_id = %s")
            params.append(user_id)
        if category_id is not None:
            conditions.append("category_id = %s")
            params.append(category_id)
        if year is not None:
            first_day = date(year, month, 1)
            next_month = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
            conditions.append("expense_date >= %s AND expense_date < %s")
            params.extend([first_day, next_month])
        if min_amount is not None:
            conditions.append("amount >= %s")
            params.append(min_amount)
        return self._find_page(conditions, params, "expense_date DESC, id DESC", page, size)