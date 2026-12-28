"""Business rules for expenses. Knows nothing about HTTP or SQL (it only calls the stores)."""
from minihttp.errors import NotFoundError, ValidationError

from app.models.expense import Expense
from app.validators.expense_validator import ExpenseValidator


class ExpenseService:
    """Expense use cases: list, get, create, update, delete.

    The stores are passed in (dependency injection), so the same service works with
    ExpenseRepository (PostgreSQL), FileExpenseStore (JSON) or a fake in tests.
    """

    def __init__(self, store, category_store):
        self.store = store                      # expenses
        self.category_store = category_store    # categories, for the owner rule

    def list_expenses(self, category_id=None, user_id=None, year=None, month=None,
                      min_amount=None, page=1, size=20):
        """Filtering and paging are done by the database. Returns (page_items, total)."""
        return self.store.find_page(
            user_id=user_id, category_id=category_id,
            year=year, month=month, min_amount=min_amount,
            page=page, size=size,
        )

    def get_expense(self, expense_id):
        """One expense, or NotFoundError (404)."""
        return self.store.find_by_id(expense_id)

    def create_expense(self, data):
        """Validate the body, check the category owner, then save. Returns the saved expense."""
        self._validate(data)
        self._check_category_owner(data)
        expense = Expense.from_dict(data)
        return self.store.create(expense)

    def update_expense(self, expense_id, data):
        """Replace an expense. 404 first if it doesn't exist; then the same checks as create."""
        self.store.find_by_id(expense_id)   # 404 first: a missing expense beats any body error
        self._validate(data)
        self._check_category_owner(data)
        expense = Expense.from_dict({**data, "id": expense_id})   # the id comes from the URL
        return self.store.update(expense)

    def delete_expense(self, expense_id):
        """Delete an expense, or NotFoundError (404)."""
        self.store.delete(expense_id)

    @staticmethod
    def _validate(data):
        """The body must be a JSON object with valid fields, else ValidationError (400)."""
        if not isinstance(data, dict):
            raise ValidationError("Request body must be a JSON object")
        ExpenseValidator.validate(data)

    def _check_category_owner(self, data):
        """Business rule: the category must exist and belong to the same user as the expense."""
        try:
            category = self.category_store.find_by_id(data["category_id"])
        except NotFoundError:
            # A bad id inside the request body is the client's input mistake: 400, not 404.
            raise ValidationError("Invalid expense data", {"category_id": "does not exist"})
        if category.user_id != data["user_id"]:
            raise ValidationError("Invalid expense data",
                                  {"category_id": "does not belong to this user"})
