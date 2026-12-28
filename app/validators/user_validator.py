"""Input checks for a user (the request body of POST / PUT /api/users)."""
import re

from minihttp.errors import ValidationError

MAX_NAME = 100           # VARCHAR(100) in schema.sql
MAX_EMAIL = 255          # VARCHAR(255) in schema.sql
EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")    # simple shape check: a@b.c


class UserValidator:
    """Collects every problem at once, so the client can fix all fields in one go."""

    @staticmethod
    def is_valid_email(email):
        """True if the whole text looks like an email address."""
        return EMAIL_PATTERN.fullmatch(email) is not None

    @staticmethod
    def validate(data):
        """Raise ValidationError (400) with a message per bad field. Return None if all is fine.

        Spaces around the name and email are allowed here; the service trims them.
        """
        errors = {}

        name = data.get("name")
        if not isinstance(name, str) or not name.strip():
            errors["name"] = "is required"
        elif len(name.strip()) > MAX_NAME:
            errors["name"] = f"must be at most {MAX_NAME} characters"

        email = data.get("email")
        if not isinstance(email, str) or not email.strip():
            errors["email"] = "is required"
        elif len(email.strip()) > MAX_EMAIL:
            errors["email"] = f"must be at most {MAX_EMAIL} characters"
        elif not UserValidator.is_valid_email(email.strip()):
            errors["email"] = "must be a valid email address"

        if errors:
            raise ValidationError("Invalid user data", errors)
