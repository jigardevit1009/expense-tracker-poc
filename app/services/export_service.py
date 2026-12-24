import csv
from pathlib import Path

CSV_HEADER = ["id", "expense_date", "category_id", "amount", "description"]


def expense_rows(expenses):
    """Yield the CSV header, then one row per expense."""
    yield CSV_HEADER
    for e in expenses:
        yield [
            e.id,
            e.expense_date.isoformat(),
            e.category_id,
            str(e.amount.amount),
            e.description or "",
        ]


def export_csv(expenses, file_path="data/expenses.csv"):
    """Write expenses to a CSV file and return its path."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(expense_rows(expenses))
    return path