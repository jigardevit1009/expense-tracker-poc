from datetime import date
from decimal import Decimal, InvalidOperation

from app.core.errors import ValidationError

MAX_AMOUNT = Decimal("9999999999.99")   # fits NUMERIC(12,2) in the database
MAX_DESCRIPTION = 255


class ExpenseValidator:

    @staticmethod
    def validate(data):
        errors = {}

        for field in ("user_id", "category_id"):
            value = data.get(field)
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                errors[field] = "must be a positive integer"

        amount = ExpenseValidator._parse_amount(data.get("amount"))
        if amount is None:
            errors["amount"] = "must be a number like 250.50"
        elif amount <= 0:
            errors["amount"] = "must be greater than 0"
        elif amount > MAX_AMOUNT:
            errors["amount"] = "is too large"

        expense_date = ExpenseValidator._parse_date(data.get("expense_date"))
        if expense_date is None:
            errors["expense_date"] = "must be a date in YYYY-MM-DD format"
        elif expense_date > date.today():
            errors["expense_date"] = "cannot be in the future"

        description = data.get("description")
        if description is not None:
            if not isinstance(description, str):
                errors["description"] = "must be text"
            elif len(description) > MAX_DESCRIPTION:
                errors["description"] = f"must be at most {MAX_DESCRIPTION} characters"

        if errors:
            raise ValidationError("Invalid expense data", errors)

    @staticmethod
    def _parse_amount(value):
        if isinstance(value, bool) or not isinstance(value, (int, float, str)):
            return None
        try:
            amount = Decimal(str(value))
        except InvalidOperation:
            return None
        return amount if amount.is_finite() else None

    @staticmethod
    def _parse_date(value):
        if not isinstance(value, str):
            return None
        try:
            return date.fromisoformat(value)
        except ValueError:
            return None