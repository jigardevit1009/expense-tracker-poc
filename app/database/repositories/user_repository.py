"""SQL access for the `users` table: generic CRUD from BaseRepository + search and paging."""
from app.database.repositories.base_repository import BaseRepository
from app.models.user import User


class UserRepository(BaseRepository):
    """Users: CRUD is inherited; a duplicate email becomes 409 "Email is already in use"."""

    table = "users"
    columns = ("name", "email")
    model = User
    label = "User"
    unique_messages = {"users_email_key": "Email is already in use"}

    def to_values(self, user):
        """Values for `columns`, in the same order."""
        return (user.name, user.email)

    def find_page(self, search=None, page=1, size=20):
        """Optional search in name OR email (case-insensitive, partial). Sorted by id.

        The brackets around the OR keep it correct if more AND filters are added later.
        """
        conditions, params = [], []
        if search:
            conditions.append("(name ILIKE %s OR email ILIKE %s)")
            pattern = f"%{search}%"
            params.extend([pattern, pattern])
        return self._find_page(conditions, params, "id", page, size)
