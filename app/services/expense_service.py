from app.core.errors import NotFoundError, ValidationError
from app.models.expense import Expense
from app.validators.expense_validator import ExpenseValidator


class ExpenseService:
    """Business rules for expenses. Knows nothing about HTTP."""

    def __init__(self, store, category_store):
        self.store = store
        self.category_store = category_store

    def list_expenses(self, category_id=None, user_id=None, year=None, month=None,
                      min_amount=None, page=1, size=20):
        """Filtering and paging are done by the database. Returns (page_items, total)."""
        return self.store.find_page(
            user_id=user_id, category_id=category_id,
            year=year, month=month, min_amount=min_amount,
            page=page, size=size,
        )

    def get_expense(self, expense_id):
        return self.store.find_by_id(expense_id)

    def create_expense(self, data):
        self._validate(data)
        self._check_category_owner(data)
        expense = Expense.from_dict(data)
        return self.store.create(expense)

    def update_expense(self, expense_id, data):
        self.store.find_by_id(expense_id)   # 404 first: a missing expense beats any body error
        self._validate(data)
        self._check_category_owner(data)
        expense = Expense.from_dict({**data, "id": expense_id})
        return self.store.update(expense)

    def delete_expense(self, expense_id):
        self.store.delete(expense_id)

    @staticmethod
    def _validate(data):
        if not isinstance(data, dict):
            raise ValidationError("Request body must be a JSON object")
        ExpenseValidator.validate(data)

    def _check_category_owner(self, data):
        """Business rule: the category must belong to the same user as the expense."""
        try:
            category = self.category_store.find_by_id(data["category_id"])
        except NotFoundError:
            # A bad id inside the request body is the client's input mistake: 400, not 404.
            raise ValidationError("Invalid expense data", {"category_id": "does not exist"})
        if category.user_id != data["user_id"]:
            raise ValidationError("Invalid expense data",
                                  {"category_id": "does not belong to this user"})