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