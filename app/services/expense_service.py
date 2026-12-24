from app.core.errors import ValidationError
from app.models.expense import Expense
from app.validators.expense_validator import ExpenseValidator
from app.services.report_service import expenses_in_month


class ExpenseService:
    """Business rules for expenses. Knows nothing about HTTP."""

    def __init__(self, store):
        self.store = store

    def list_expenses(self, category_id=None, user_id=None, year=None, month=None, page=1, size=20):
        """Filter, sort newest first, then cut out one page. Returns (page_items, total)."""
        expenses = self.store.find_all()
        if category_id is not None:
            expenses = [e for e in expenses if e.category_id == category_id]
        if user_id is not None:
            expenses = [e for e in expenses if e.user_id == user_id]
        if year is not None:
            expenses = list(expenses_in_month(expenses, year, month))
        expenses.sort(key=lambda e: (e.expense_date, e.id), reverse=True)
        total = len(expenses)
        start = (page - 1) * size
        return expenses[start:start + size], total

    def get_expense(self, expense_id):
        return self.store.find_by_id(expense_id)

    def create_expense(self, data):
        self._validate(data)
        expense = Expense.from_dict(data)
        return self.store.create(expense)

    def update_expense(self, expense_id, data):
        self._validate(data)
        expense = Expense.from_dict({**data, "id": expense_id})
        return self.store.update(expense)

    def delete_expense(self, expense_id):
        self.store.delete(expense_id)

    @staticmethod
    def _validate(data):
        if not isinstance(data, dict):
            raise ValidationError("Request body must be a JSON object")
        ExpenseValidator.validate(data)