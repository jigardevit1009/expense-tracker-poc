"""The Category model: a spending group (Food, Rent...). Each user has their own list."""


class Category:
    """A spending group (Food, Rent...). Each user has their own list."""

    def __init__(self, user_id, name, description=None, id=None):
        self.id = id
        self.user_id = user_id
        self.name = name
        self.description = description

    @classmethod
    def from_dict(cls, data):
        """Build from JSON-style data (the request body after cleaning)."""
        return cls(user_id=data["user_id"], name=data["name"],
                   description=data.get("description"), id=data.get("id"))

    @classmethod
    def from_row(cls, row):
        """Build from a database row (dict)."""
        return cls(user_id=row["user_id"], name=row["name"],
                   description=row["description"], id=row["id"])

    def to_dict(self):
        """JSON-ready dict for responses."""
        return {"id": self.id, "user_id": self.user_id, "name": self.name,
                "description": self.description}

    def __repr__(self):
        return f"Category(id={self.id!r}, user_id={self.user_id!r}, name={self.name!r})"
