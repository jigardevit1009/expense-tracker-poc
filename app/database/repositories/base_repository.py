from psycopg import errors, sql

from app.core.errors import NotFoundError, ValidationError
from app.database.connection import get_transaction
from app.core.errors import NotFoundError, ValidationError


class BaseRepository:
    """Generic CRUD for one table. A subclass sets the 4 class attributes and to_values()."""

    table = None      # table name, e.g. "expenses"
    columns = ()      # columns we write on INSERT/UPDATE (not id, not timestamps)
    model = None      # model class with a from_row(row) classmethod
    label = "Record"  # used in error messages: "Expense 5 not found"

    def to_values(self, entity):
        """Return the values for self.columns, in the same order. Subclasses override this."""
        raise NotImplementedError

    def find_all(self):
        query = sql.SQL("SELECT * FROM {} ORDER BY id").format(sql.Identifier(self.table))
        with get_transaction() as cur:
            rows = cur.execute(query).fetchall()
        return [self.model.from_row(row) for row in rows]

    def find_by_id(self, entity_id):
        query = sql.SQL("SELECT * FROM {} WHERE id = %s").format(sql.Identifier(self.table))
        with get_transaction() as cur:
            row = cur.execute(query, (entity_id,)).fetchone()
        if row is None:
            raise NotFoundError(f"{self.label} {entity_id} not found")
        return self.model.from_row(row)

    def create(self, entity):
        query = sql.SQL("INSERT INTO {} ({}) VALUES ({}) RETURNING *").format(
            sql.Identifier(self.table),
            sql.SQL(", ").join(sql.Identifier(c) for c in self.columns),
            sql.SQL(", ").join(sql.Placeholder() for _ in self.columns),
        )
        try:
            with get_transaction() as cur:
                row = cur.execute(query, self.to_values(entity)).fetchone()
        except errors.ForeignKeyViolation:
            raise ValidationError(f"{self.label} refers to a record that does not exist")
        return self.model.from_row(row)

    def update(self, entity):
        query = sql.SQL("UPDATE {} SET {} WHERE id = %s RETURNING *").format(
            sql.Identifier(self.table),
            sql.SQL(", ").join(sql.SQL("{} = %s").format(sql.Identifier(c)) for c in self.columns),
        )
        try:
            with get_transaction() as cur:
                row = cur.execute(query, (*self.to_values(entity), entity.id)).fetchone()
        except errors.ForeignKeyViolation:
            raise ValidationError(f"{self.label} refers to a record that does not exist")
        if row is None:
            raise NotFoundError(f"{self.label} {entity.id} not found")
        return self.model.from_row(row)

    def delete(self, entity_id):
        query = sql.SQL("DELETE FROM {} WHERE id = %s").format(sql.Identifier(self.table))
        with get_transaction() as cur:
            cur.execute(query, (entity_id,))
            deleted = cur.rowcount
        if deleted == 0:
            raise NotFoundError(f"{self.label} {entity_id} not found")