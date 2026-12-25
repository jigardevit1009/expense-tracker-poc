from app.core.errors import ValidationError

MAX_NAME = 50            # VARCHAR(50) in schema.sql
MAX_DESCRIPTION = 255


class CategoryValidator:

    @staticmethod
    def validate(data):
        errors = {}

        user_id = data.get("user_id")
        if isinstance(user_id, bool) or not isinstance(user_id, int) or user_id <= 0:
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
