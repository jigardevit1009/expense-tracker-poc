import unittest

from app.models.expense import Expense
from app.models.money import Money
from app.services import report_service as rs


class TestReports(unittest.TestCase):

    def setUp(self):
        data = [
            {"user_id": 1, "category_id": 1, "amount": "250.50", "expense_date": "2026-12-01"},
            {"user_id": 1, "category_id": 2, "amount": "1200",   "expense_date": "2026-12-05"},
            {"user_id": 1, "category_id": 1, "amount": "80",     "expense_date": "2026-11-28"},
        ]
        self.expenses = [Expense.from_dict(d) for d in data]

    def test_total(self):
        self.assertEqual(rs.total(self.expenses), Money("1530.50"))   # total should be Money("1530.50")

    def test_total_of_empty_list_is_zero(self):
        self.assertEqual(rs.total([]), Money("0"))

    def test_monthly_total_ignores_other_months(self):
        self.assertEqual(rs.monthly_total(self.expenses, 2026, 12), Money("1450.50"))# December only: 250.50 + 1200

    def test_top_expenses_biggest_first(self):
        self.assertEqual(rs.top_expenses(self.expenses,1)[0].amount, Money("1200"))   # top 1 should be the 1200 expense: check its .amount

    def test_expenses_in_month_yields_only_that_month(self):
        self.assertEqual(rs.total(rs.expenses_in_month(self.expenses, 2026, 12)), Money("1450.50"))


if __name__ == "__main__":
    unittest.main()