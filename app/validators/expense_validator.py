"""Input checks for an expense (the request body of POST / PUT /api/expenses)."""
from datetime import date

from minihttp.errors import ValidationError

from app.validators.rules import MAX_AMOUNT, MAX_DESCRIPTION, is_positive_int, parse_amount, parse_date


class ExpenseValidator:
    """Collects every problem at once, so the client can fix all fields in one go."""

    @staticmethod
    def validate(data):
        """Raise ValidationError (400) with a message per bad field. Return None if all is fine."""
        errors = {}

        for field in ("user_id", "category_id"):
            if not is_positive_int(data.get(field)):
                errors[field] = "must be a positive integer"

        amount = parse_amount(data.get("amount"))
        if amount is None:
            errors["amount"] = "must be a number like 250.50"
        elif amount <= 0:
            errors["amount"] = "must be greater than 0"
        elif amount > MAX_AMOUNT:
            errors["amount"] = "is too large"

        expense_date = parse_date(data.get("expense_date"))
        if expense_date is None:
            errors["expense_date"] = "must be a date in YYYY-MM-DD format"
        elif expense_date > date.today():
            errors["expense_date"] = "cannot be in the future"

        description = data.get("description")           # optional
        if description is not None:
            if not isinstance(description, str):
                errors["description"] = "must be text"
            elif len(description) > MAX_DESCRIPTION:
                errors["description"] = f"must be at most {MAX_DESCRIPTION} characters"

        if errors:
            raise ValidationError("Invalid expense data", errors)
