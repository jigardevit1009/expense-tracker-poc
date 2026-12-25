"""Generic CRUD for one table. Each repository subclass only describes its table.

    class UserRepository(BaseRepository):
        table = "users"
        columns = ("name", "email")
        model = User
        label = "User"
        def to_values(self, user): return (user.name, user.email)

Safety rules used everywhere here:
    values   -> always %s parameters (never put into the SQL text)
    names    -> sql.Identifier(...) (table and column names, safely quoted)
    sql.SQL  -> only for fixed text written by developers, never request input
"""
from contextlib import contextmanager

from psycopg import errors, sql

from minihttp.errors import ConflictError, NotFoundError, ValidationError

from app.database.connection import get_transaction


class BaseRepository:
    """Generic CRUD for one table. A subclass sets the class attributes and to_values()."""

    table = None           # table name, e.g. "expenses"
    columns = ()           # columns we write on INSERT/UPDATE (not id, not timestamps)
    model = None           # model class with a from_row(row) classmethod
    label = "Record"       # used in error messages: "Expense 5 not found"
    unique_messages = {}   # constraint name -> message for 409 Conflict

    def to_values(self, entity):
        """Return the values for self.columns, in the same order. Subclasses override this."""
        raise NotImplementedError

    @contextmanager
    def _db_errors(self, deleting=False):
        """Turn database constraint errors into app errors.

        Foreign key on INSERT/UPDATE -> 400 (points to a missing row).
        Foreign key on DELETE        -> 409 (other rows still point here).
        Unique                       -> 409, message looked up by constraint name.
        """
        try:
            yield
        except errors.ForeignKeyViolation:
            if deleting:
                raise ConflictError(f"{self.label} is in use and cannot be deleted")
            raise ValidationError(f"{self.label} refers to a record that does not exist")
        except errors.UniqueViolation as e:
            message = self.unique_messages.get(e.diag.constraint_name, f"{self.label} already exists")
            raise ConflictError(message)

    def _find_page(self, conditions, params, order_by, page, size):
        """Shared paging: COUNT(*) for the total, then one page of rows. Returns (items, total).

        `conditions` and `order_by` must be fixed text written by developers; user values
        go only in `params`, in the same order as the %s placeholders.
        """
        where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
        count_query = sql.SQL("SELECT COUNT(*) AS total FROM {table} {where}").format(
            table=sql.Identifier(self.table), where=sql.SQL(where))
        page_query = sql.SQL("SELECT * FROM {table} {where} ORDER BY {order} LIMIT %s OFFSET %s").format(
            table=sql.Identifier(self.table), where=sql.SQL(where), order=sql.SQL(order_by))
        with get_transaction() as cur:
            total = cur.execute(count_query, params).fetchone()["total"]
            rows = cur.execute(page_query, [*params, size, (page - 1) * size]).fetchall()
        return [self.model.from_row(row) for row in rows], total

    def find_all(self):
        """Every row of the table, ordered by id."""
        query = sql.SQL("SELECT * FROM {} ORDER BY id").format(sql.Identifier(self.table))
        with get_transaction() as cur:
            rows = cur.execute(query).fetchall()
        return [self.model.from_row(row) for row in rows]

    def find_by_id(self, entity_id):
        """One row by id, or NotFoundError (404)."""
        query = sql.SQL("SELECT * FROM {} WHERE id = %s").format(sql.Identifier(self.table))
        with get_transaction() as cur:
            row = cur.execute(query, (entity_id,)).fetchone()
        if row is None:
            raise NotFoundError(f"{self.label} {entity_id} not found")
        return self.model.from_row(row)

    def create(self, entity):
        """INSERT the entity and return the saved row (with its new id) as a model."""
        query = sql.SQL("INSERT INTO {} ({}) VALUES ({}) RETURNING *").format(
            sql.Identifier(self.table),
            sql.SQL(", ").join(sql.Identifier(c) for c in self.columns),
            sql.SQL(", ").join(sql.Placeholder() for _ in self.columns),
        )
        # _db_errors is the outer block, so the transaction rolls back before the error is translated.
        with self._db_errors(), get_transaction() as cur:
            row = cur.execute(query, self.to_values(entity)).fetchone()
        return self.model.from_row(row)

    def update(self, entity):
        """UPDATE the row with entity.id and return the saved row, or NotFoundError (404)."""
        query = sql.SQL("UPDATE {} SET {} WHERE id = %s RETURNING *").format(
            sql.Identifier(self.table),
            sql.SQL(", ").join(sql.SQL("{} = %s").format(sql.Identifier(c)) for c in self.columns),
        )
        with self._db_errors(), get_transaction() as cur:
            row = cur.execute(query, (*self.to_values(entity), entity.id)).fetchone()
        if row is None:
            raise NotFoundError(f"{self.label} {entity.id} not found")
        return self.model.from_row(row)

    def delete(self, entity_id):
        """DELETE the row, or NotFoundError (404). A row still in use -> ConflictError (409)."""
        query = sql.SQL("DELETE FROM {} WHERE id = %s").format(sql.Identifier(self.table))
        with self._db_errors(deleting=True), get_transaction() as cur:
            cur.execute(query, (entity_id,))
            deleted = cur.rowcount
        if deleted == 0:
            raise NotFoundError(f"{self.label} {entity_id} not found")
