class User:
    """A person who owns categories and expenses."""

    def __init__(self, name, email, id=None):
        self.id = id
        self.name = name
        self.email = email

    @classmethod
    def from_dict(cls, data):
        return cls(
            name=data["name"],
            email=data["email"],
            id=data.get("id"),
        )

    @classmethod
    def from_row(cls, row):
        """Build a User from a database row (dict)."""
        return cls(name=row["name"], email=row["email"], id=row["id"])

    def to_dict(self):
        return {"id": self.id, "name": self.name, "email": self.email}

    def __repr__(self):
        return f"User(id={self.id!r}, name={self.name!r}, email={self.email!r})"