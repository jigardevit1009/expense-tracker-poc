from app.database.repositories.base_repository import BaseRepository
from app.models.user import User


class UserRepository(BaseRepository):
    table = "users"
    columns = ("name", "email")
    model = User
    label = "User"
    unique_messages = {"users_email_key": "Email is already in use"}

    def to_values(self, user):
        return (user.name, user.email)

    def find_page(self, search=None, page=1, size=20):
        """Optional search in name OR email (case-insensitive, partial)."""
        conditions, params = [], []
        if search:
            conditions.append("(name ILIKE %s OR email ILIKE %s)")
            pattern = f"%{search}%"
            params.extend([pattern, pattern])
        return self._find_page(conditions, params, "id", page, size)