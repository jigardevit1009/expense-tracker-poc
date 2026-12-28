"""SQL access for the `incomes` table: generic CRUD from BaseRepository + filtered paging."""
from app.database.repositories.base_repository import BaseRepository
from app.models.income import Income
from app.utils.dates import month_range


class IncomeRepository(BaseRepository):
    """Incomes: CRUD is inherited; find_page adds the list filters."""

    table = "incomes"
    columns = ("user_id", "source", "amount", "description", "income_date")
    model = Income
    label = "Income"

    def to_values(self, income):
        """Values for `columns`, in the same order (Money -> Decimal for the amount)."""
        return (income.user_id, income.source, income.amount.amount,
                income.description, income.income_date)

    def find_page(self, user_id=None, source=None, year=None, month=None, page=1, size=20):
        """Optional filters: owner, source (exact, case-insensitive), month. Newest first."""
        conditions, params = [], []
        if user_id is not None:
            conditions.append("user_id = %s")
            params.append(user_id)
        if source:
            conditions.append("LOWER(source) = LOWER(%s)")
            params.append(source)
        if year is not None:
            conditions.append("income_date >= %s AND income_date < %s")
            params.extend(month_range(year, month))
        return self._find_page(conditions, params, "income_date DESC, id DESC", page, size)
