from app.core.errors import ValidationError
from app.models.income import Income
from app.validators.income_validator import IncomeValidator


class IncomeService:
    """Business rules for incomes. Knows nothing about HTTP."""

    def __init__(self, store):
        self.store = store

    def list_incomes(self, user_id=None, source=None, year=None, month=None, page=1, size=20):
        return self.store.find_page(user_id=user_id, source=source, year=year, month=month,
                                    page=page, size=size)

    def get_income(self, income_id):
        return self.store.find_by_id(income_id)

    def create_income(self, data):
        return self.store.create(Income.from_dict(self._clean(data)))

    def update_income(self, income_id, data):
        self.store.find_by_id(income_id)   # 404 first
        return self.store.update(Income.from_dict({**self._clean(data), "id": income_id}))

    def delete_income(self, income_id):
        self.store.delete(income_id)

    @staticmethod
    def _clean(data):
        """Validate, then normalise: trim the source; empty description -> None (NULL)."""
        if not isinstance(data, dict):
            raise ValidationError("Request body must be a JSON object")
        IncomeValidator.validate(data)
        description = (data.get("description") or "").strip() or None
        return {**data, "source": data["source"].strip(), "description": description}
