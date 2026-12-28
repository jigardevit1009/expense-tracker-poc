"""Business rules for categories. Knows nothing about HTTP or SQL (it only calls the store)."""
from minihttp.errors import ValidationError

from app.models.category import Category
from app.validators.category_validator import CategoryValidator


class CategoryService:
    """Category use cases: list, get, create, update, delete."""

    def __init__(self, store):
        self.store = store

    def list_categories(self, user_id=None, page=1, size=20):
        """One page of categories, optionally for one user. Returns (categories, total)."""
        return self.store.find_page(user_id=user_id, page=page, size=size)

    def get_category(self, category_id):
        """One category, or NotFoundError (404)."""
        return self.store.find_by_id(category_id)

    def create_category(self, data):
        """Validate and normalise the body, then save. Same name for the same user -> 409."""
        return self.store.create(Category.from_dict(self._clean(data)))

    def update_category(self, category_id, data):
        """Change a category's name/description. 404 if missing; the owner can't change (400)."""
        existing = self.store.find_by_id(category_id)   # 404 first
        clean = self._clean(data)
        if clean["user_id"] != existing.user_id:
            # Moving a category would leave its expenses pointing at another user's category.
            raise ValidationError("Invalid category data", {"user_id": "cannot be changed"})
        return self.store.update(Category.from_dict({**clean, "id": category_id}))

    def delete_category(self, category_id):
        """Delete a category. 404 if missing; 409 if expenses still use it."""
        self.store.delete(category_id)

    @staticmethod
    def _clean(data):
        """Validate, then normalise: trim the name; a missing/blank description -> None (NULL)."""
        if not isinstance(data, dict):
            raise ValidationError("Request body must be a JSON object")
        CategoryValidator.validate(data)
        description = (data.get("description") or "").strip() or None
        return {"user_id": data["user_id"], "name": data["name"].strip(), "description": description}
