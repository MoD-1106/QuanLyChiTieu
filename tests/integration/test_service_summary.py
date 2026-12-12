import unittest

from expense_tracker.service import summarize
from expense_tracker.storage import JsonStore
from tests.helpers import TempDataDirMixin, make_expense, sample_expenses, seed


class SummarizeTest(TempDataDirMixin, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.store = JsonStore(self.data_file)

    def test_grouped_and_sorted_desc(self):
        seed(self.data_file, sample_expenses())
        result = summarize(self.store)
        self.assertEqual(
            [(c.category, c.total, c.count) for c in result.categories],
            [("đi lại", 200000, 1), ("ăn uống", 80000, 2)],
        )
        self.assertEqual((result.total, result.count), (280000, 3))

    def test_ties_sorted_by_name(self):
        seed(self.data_file, [make_expense(1, 100, "c"), make_expense(2, 100, "b"), make_expense(3, 500, "a")])
        names = [c.category for c in summarize(self.store).categories]
        self.assertEqual(names, ["a", "b", "c"])

    def test_empty(self):
        result = summarize(self.store)
        self.assertEqual(result.categories, [])
        self.assertEqual((result.total, result.count), (0, 0))

    def test_totals_are_int(self):
        seed(self.data_file, sample_expenses())
        result = summarize(self.store)
        self.assertIs(type(result.total), int)
        self.assertTrue(all(type(c.total) is int and type(c.count) is int for c in result.categories))


if __name__ == "__main__":
    unittest.main()
