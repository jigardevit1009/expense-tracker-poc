"""The User model: a person who owns categories, expenses and incomes."""


class User:
    """A person who owns categories, expenses and incomes."""

    def __init__(self, name, email, id=None):
        self.id = id
        self.name = name
        self.email = email

    @classmethod
    def from_dict(cls, data):
        """Build from JSON-style data (the request body after cleaning)."""
        return cls(
            name=data["name"],
            email=data["email"],
            id=data.get("id"),
        )

    @classmethod
    def from_row(cls, row):
        """Build from a database row (dict)."""
        return cls(name=row["name"], email=row["email"], id=row["id"])

    def to_dict(self):
        """JSON-ready dict for responses."""
        return {"id": self.id, "name": self.name, "email": self.email}

    def __repr__(self):
        return f"User(id={self.id!r}, name={self.name!r}, email={self.email!r})"
