"""Input checks for a category (the request body of POST / PUT /api/categories)."""
from minihttp.errors import ValidationError

from app.validators.rules import MAX_DESCRIPTION, is_positive_int

MAX_NAME = 50            # VARCHAR(50) in schema.sql


class CategoryValidator:
    """Collects every problem at once, so the client can fix all fields in one go."""

    @staticmethod
    def validate(data):
        """Raise ValidationError (400) with a message per bad field. Return None if all is fine."""
        errors = {}

        if not is_positive_int(data.get("user_id")):
            errors["user_id"] = "must be a positive integer"

        name = data.get("name")
        if not isinstance(name, str) or not name.strip():
            errors["name"] = "is required"
        elif len(name.strip()) > MAX_NAME:
            errors["name"] = f"must be at most {MAX_NAME} characters"

        description = data.get("description")       # optional
        if description is not None:
            if not isinstance(description, str):
                errors["description"] = "must be a string"
            elif len(description.strip()) > MAX_DESCRIPTION:
                errors["description"] = f"must be at most {MAX_DESCRIPTION} characters"

        if errors:
            raise ValidationError("Invalid category data", errors)
