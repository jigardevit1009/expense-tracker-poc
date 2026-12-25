import re
from app.core.errors import ValidationError

MAX_NAME = 100
MAX_EMAIL = 255
EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")

class UserValidator:

    @staticmethod
    def is_valid_email(email):
        return EMAIL_PATTERN.fullmatch(email) is not None
    
    @staticmethod
    def validate(data):
        error = {}

        name = data.get("name")
        if not isinstance(name,str) or not name.strip():
            error["name"] = "is required"
        elif len(name.strip()) > MAX_NAME:
            error["name"] = f"must be at most {MAX_NAME} characters"

        email = data.get("email")
        if not isinstance(email,str) or not email.strip():
            error["email"] = "is required"
        elif len(email.strip()) > MAX_EMAIL:
            error["email"] = f"must be at most {MAX_EMAIL} characters"
        elif not UserValidator.is_valid_email(email.strip()):
            error["email"] = "must be a valid email address"

        if error:
            raise ValidationError("Invalid user data", error)