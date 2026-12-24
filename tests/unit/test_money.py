import unittest
from decimal import Decimal

from app.models.money import Money


class TestMoney(unittest.TestCase):

    def test_rounds_to_two_decimals(self):
        self.assertEqual(Money("2.345").amount, Decimal("2.35"))

    def test_add(self):
        self.assertEqual(Money("10.50") + Money("5"), Money("15.50"))

    def test_multiply_by_int_on_both_sides(self):
        self.assertEqual(Money("49.99") * 3, Money("149.97"))
        self.assertEqual(3 * Money("49.99"), Money("149.97"))

    def test_multiply_by_float_is_refused(self):
        with self.assertRaises(TypeError):
            Money("10") * 0.5

    def test_equal_values_have_same_hash(self):
        self.assertEqual(len({Money("5"), Money("5.00")}), 1)


if __name__ == "__main__":
    unittest.main()