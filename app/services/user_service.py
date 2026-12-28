"""Business rules for users. Knows nothing about HTTP or SQL (it only calls the store)."""
from minihttp.errors import ValidationError

from app.models.user import User
from app.validators.user_validator import UserValidator


class UserService:
    """User use cases: list/search, get, create, update, delete."""

    def __init__(self, store):
        self.store = store

    def list_users(self, search=None, page=1, size=20):
        """One page of users, optionally searched by name or email. Returns (users, total)."""
        return self.store.find_page(search=search, page=page, size=size)

    def get_user(self, user_id):
        """One user, or NotFoundError (404)."""
        return self.store.find_by_id(user_id)

    def create_user(self, data):
        """Validate and normalise the body, then save. A duplicate email -> ConflictError (409)."""
        return self.store.create(User.from_dict(self._clean(data)))

    def update_user(self, user_id, data):
        """Replace a user's name and email. 404 if missing, 409 if the email is taken."""
        return self.store.update(User.from_dict({**self._clean(data), "id": user_id}))

    def delete_user(self, user_id):
        """Delete a user (the database also deletes their categories, expenses and incomes)."""
        self.store.delete(user_id)

    @staticmethod
    def _clean(data):
        """Validate, then normalise: trim the name; trim and lowercase the email.

        Lowercasing makes "RAVI@example.com" and "ravi@example.com" the same email,
        so the database's UNIQUE rule (which is case-sensitive) catches the duplicate.
        """
        if not isinstance(data, dict):
            raise ValidationError("Request body must be a JSON object")
        UserValidator.validate(data)
        return {"name": data["name"].strip(), "email": data["email"].strip().lower()}
