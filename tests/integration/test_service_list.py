import unittest

from expense_tracker.errors import InvalidCategoryError
from expense_tracker.service import list_expenses
from expense_tracker.storage import JsonStore
from tests.helpers import TempDataDirMixin, make_expense, sample_expenses, seed


class ListExpensesTest(TempDataDirMixin, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.store = JsonStore(self.data_file)

    def test_unfiltered_in_id_order_with_total(self):
        seed(self.data_file, reversed(sample_expenses()))
        result = list_expenses(self.store)
        self.assertEqual([e.id for e in result.expenses], [1, 2, 3])
        self.assertEqual(result.count, 3)
        self.assertEqual(result.total, 280000)
        self.assertIsNone(result.category)

    def test_filter_is_normalized(self):
        seed(self.data_file, sample_expenses())
        result = list_expenses(self.store, "ĂN UỐNG ")
        self.assertEqual([e.id for e in result.expenses], [1, 3])
        self.assertEqual(result.total, 80000)
        self.assertEqual(result.category, "ăn uống")

    def test_unknown_category_empty(self):
        seed(self.data_file, sample_expenses())
        result = list_expenses(self.store, "không có")
        self.assertEqual(result.expenses, [])
        self.assertEqual((result.count, result.total), (0, 0))

    def test_missing_file_empty_and_not_created(self):
        result = list_expenses(self.store)
        self.assertEqual((result.count, result.total), (0, 0))
        self.assertFalse(self.data_file.exists())

    def test_large_amounts_exact(self):
        seed(self.data_file, [make_expense(1, 9_000_000_000_000, "x"), make_expense(2, 9_000_000_000_000, "x")])
        result = list_expenses(self.store)
        self.assertEqual(result.total, 18_000_000_000_000)
        self.assertIs(type(result.total), int)

    def test_blank_filter_rejected(self):
        with self.assertRaises(InvalidCategoryError):
            list_expenses(self.store, "  ")


if __name__ == "__main__":
    unittest.main()
