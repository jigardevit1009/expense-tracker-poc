import json
import logging
from pathlib import Path

from app.core.errors import NotFoundError
from app.models.expense import Expense
from app.utils.decorators import log_execution_time

logger = logging.getLogger(__name__)

class FileExpenseStore:
    """Saves expenses as a JSON list in one file."""

    def __init__(self, file_path="data/expenses.json"):
        self.file_path = Path(file_path)

    def _read_all(self):
        if not self.file_path.exists():
            return []
        with open(self.file_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _write_all(self, rows):
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(rows, f, indent=2, ensure_ascii=False)

    @log_execution_time
    def create(self, expense):
        rows = self._read_all()
        expense.id = max((row["id"] for row in rows), default=0) + 1
        rows.append(expense.to_dict())
        self._write_all(rows)
        logger.info("Created expense %s", expense.id)
        return expense

    @log_execution_time
    def find_all(self):
        return [Expense.from_dict(row) for row in self._read_all()]

    def find_by_id(self, expense_id):
        for row in self._read_all():
            if row["id"] == expense_id:
                return Expense.from_dict(row)
        logger.warning("Expense %s not found", expense_id)
        raise NotFoundError(f"Expense {expense_id} not found")

    def update(self,expense):
        rows = self._read_all()
        for i, row in enumerate(rows):
            if row["id"] == expense.id:
                rows[i] = expense.to_dict()
                self._write_all(rows)
                return expense
        raise NotFoundError(f"Expense {expense.id} not found")

    def delete(self, expense_id):
        rows = self._read_all()
        remaining = [row for row in rows if row["id"] != expense_id]
        if len(remaining) == len(rows):
            raise NotFoundError(f"Expense {expense_id} not found")
        self._write_all(remaining)
        logger.info("Deleted expense %s", expense_id)