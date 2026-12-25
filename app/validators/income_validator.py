"""Input checks for an income (the request body of POST / PUT /api/incomes)."""
from datetime import date

from minihttp.errors import ValidationError

from app.validators.rules import MAX_AMOUNT, MAX_DESCRIPTION, is_positive_int, parse_amount, parse_date

MAX_SOURCE = 100         # VARCHAR(100) in schema.sql


class IncomeValidator:
    """Same money and date rules as expenses, plus a required `source`."""

    @staticmethod
    def validate(data):
        """Raise ValidationError (400) with a message per bad field. Return None if all is fine."""
        errors = {}

        if not is_positive_int(data.get("user_id")):
            errors["user_id"] = "must be a positive integer"

        source = data.get("source")
        if not isinstance(source, str) or not source.strip():
            errors["source"] = "is required"
        elif len(source.strip()) > MAX_SOURCE:
            errors["source"] = f"must be at most {MAX_SOURCE} characters"

        amount = parse_amount(data.get("amount"))
        if amount is None:
            errors["amount"] = "must be a number like 250.50"
        elif amount <= 0:
            errors["amount"] = "must be greater than 0"
        elif amount > MAX_AMOUNT:
            errors["amount"] = "is too large"

        income_date = parse_date(data.get("income_date"))
        if income_date is None:
            errors["income_date"] = "must be a date in YYYY-MM-DD format"
        elif income_date > date.today():
            errors["income_date"] = "cannot be in the future"

        description = data.get("description")           # optional
        if description is not None:
            if not isinstance(description, str):
                errors["description"] = "must be text"
            elif len(description.strip()) > MAX_DESCRIPTION:
                errors["description"] = f"must be at most {MAX_DESCRIPTION} characters"

        if errors:
            raise ValidationError("Invalid income data", errors)
