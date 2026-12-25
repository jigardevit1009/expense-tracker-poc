from app.core.errors import ValidationError
from app.models.user import User
from app.validators.user_validator import UserValidator


class UserService:
    """Business rules for users. Knows nothing about HTTP."""

    def __init__(self, store):
        self.store = store

    def list_users(self, search=None, page=1, size=20):
        return self.store.find_page(search=search, page=page, size=size)

    def get_user(self, user_id):
        return self.store.find_by_id(user_id)

    def create_user(self, data):
        return self.store.create(User.from_dict(self._clean(data)))

    def update_user(self, user_id, data):
        return self.store.update(User.from_dict({**self._clean(data), "id": user_id}))

    def delete_user(self, user_id):
        self.store.delete(user_id)

    @staticmethod
    def _clean(data):
        """Validate, then normalise: trim the name; trim and lowercase the email."""
        if not isinstance(data, dict):
            raise ValidationError("Request body must be a JSON object")
        UserValidator.validate(data)
        return {"name": data["name"].strip(), "email": data["email"].strip().lower()}