from datetime import date

from app.core.errors import ValidationError
from app.validators.expense_validator import MAX_AMOUNT, MAX_DESCRIPTION, ExpenseValidator

MAX_SOURCE = 100         # VARCHAR(100) in schema.sql


class IncomeValidator:
    """Same money and date rules as expenses (reused), plus a required `source`."""

    @staticmethod
    def validate(data):
        errors = {}

        user_id = data.get("user_id")
        if isinstance(user_id, bool) or not isinstance(user_id, int) or user_id <= 0:
            errors["user_id"] = "must be a positive integer"

        source = data.get("source")
        if not isinstance(source, str) or not source.strip():
            errors["source"] = "is required"
        elif len(source.strip()) > MAX_SOURCE:
            errors["source"] = f"must be at most {MAX_SOURCE} characters"

        amount = ExpenseValidator._parse_amount(data.get("amount"))
        if amount is None:
            errors["amount"] = "must be a number like 250.50"
        elif amount <= 0:
            errors["amount"] = "must be greater than 0"
        elif amount > MAX_AMOUNT:
            errors["amount"] = "is too large"

        income_date = ExpenseValidator._parse_date(data.get("income_date"))
        if income_date is None:
            errors["income_date"] = "must be a date in YYYY-MM-DD format"
        elif income_date > date.today():
            errors["income_date"] = "cannot be in the future"

        description = data.get("description")
        if description is not None:
            if not isinstance(description, str):
                errors["description"] = "must be text"
            elif len(description.strip()) > MAX_DESCRIPTION:
                errors["description"] = f"must be at most {MAX_DESCRIPTION} characters"

        if errors:
            raise ValidationError("Invalid income data", errors)
