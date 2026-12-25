from app.database.repositories.base_repository import BaseRepository
from app.models.category import Category


class CategoryRepository(BaseRepository):
    table = "categories"
    columns = ("user_id", "name", "description")
    model = Category
    label = "Category"
    unique_messages = {"uq_category_user_name": "Category name already exists for this user"}

    def to_values(self, category):
        return (category.user_id, category.name, category.description)

    def find_page(self, user_id=None, page=1, size=20):
        """Optional filter by owner. Sorted by owner, then name (A-Z)."""
        conditions, params = [], []
        if user_id is not None:
            conditions.append("user_id = %s")
            params.append(user_id)
        return self._find_page(conditions, params, "user_id, name", page, size)
