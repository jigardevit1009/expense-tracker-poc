"""Business rules for incomes. Knows nothing about HTTP or SQL (it only calls the store)."""
from minihttp.errors import ValidationError

from app.models.income import Income
from app.validators.income_validator import IncomeValidator


class IncomeService:
    """Income use cases: list, get, create, update, delete."""

    def __init__(self, store):
        self.store = store

    def list_incomes(self, user_id=None, source=None, year=None, month=None, page=1, size=20):
        """One page of incomes with optional filters. Returns (incomes, total)."""
        return self.store.find_page(user_id=user_id, source=source, year=year, month=month,
                                    page=page, size=size)

    def get_income(self, income_id):
        """One income, or NotFoundError (404)."""
        return self.store.find_by_id(income_id)

    def create_income(self, data):
        """Validate and normalise the body, then save. An unknown user -> 400."""
        return self.store.create(Income.from_dict(self._clean(data)))

    def update_income(self, income_id, data):
        """Replace an income. 404 first if it doesn't exist; then the same checks as create."""
        self.store.find_by_id(income_id)   # 404 first
        return self.store.update(Income.from_dict({**self._clean(data), "id": income_id}))

    def delete_income(self, income_id):
        """Delete an income, or NotFoundError (404)."""
        self.store.delete(income_id)

    @staticmethod
    def _clean(data):
        """Validate, then normalise: trim the source; a missing/blank description -> None (NULL)."""
        if not isinstance(data, dict):
            raise ValidationError("Request body must be a JSON object")
        IncomeValidator.validate(data)
        description = (data.get("description") or "").strip() or None
        return {**data, "source": data["source"].strip(), "description": description}
