"""T036: thêm, lọc, tổng hợp theo khoá không dấu (data-model.md Category.key)."""

import unittest

from expense_tracker.service import add_expense, list_expenses, summarize
from expense_tracker.storage import JsonStore
from tests.helpers import TempDataDirMixin, make_expense, sample_expenses, seed


class AddReusesExistingCategoryTest(TempDataDirMixin, unittest.TestCase):
    def test_reuses_existing_name(self):
        seed(self.data_file, sample_expenses())
        store = JsonStore(self.data_file)
        self.assertEqual(add_expense(store, "1000", "an-uong", "").category, "ăn uống")
        self.assertEqual(add_expense(store, "1000", "DI LAI", "").category, "đi lại")

    def test_new_category_keeps_normalized_input(self):
        store = JsonStore(self.data_file)
        self.assertEqual(add_expense(store, "1000", " Cà  Phê ", "").category, "cà phê")
        self.assertEqual(add_expense(store, "1000", "ca-phe", "").category, "cà phê")


class ListMatchesByKeyTest(TempDataDirMixin, unittest.TestCase):
    def setUp(self):
        super().setUp()
        seed(self.data_file, sample_expenses())
        self.store = JsonStore(self.data_file)

    def test_unaccented_filter(self):
        for keyword in ["an-uong", "an uong", "AN_UONG", "ăn uống"]:
            with self.subTest(keyword=keyword):
                result = list_expenses(self.store, keyword)
                self.assertEqual([e.id for e in result.expenses], [1, 3])
                self.assertEqual(result.total, 80000)
                self.assertEqual(result.category, "ăn uống")

    def test_no_match_returns_normalized_keyword(self):
        result = list_expenses(self.store, " Không Có ")
        self.assertEqual(result.expenses, [])
        self.assertEqual(result.category, "không có")


class SummaryGroupsByKeyTest(TempDataDirMixin, unittest.TestCase):
    def test_legacy_variants_merged_with_first_name(self):
        seed(
            self.data_file,
            [
                make_expense(2, 80000, "di-lai"),
                make_expense(3, 50000, "ăn uống"),
                make_expense(5, 200000, "đi lại"),
            ],
        )
        result = summarize(JsonStore(self.data_file))
        self.assertEqual(
            [(c.category, c.total, c.count) for c in result.categories],
            [("di-lai", 280000, 2), ("ăn uống", 50000, 1)],
        )
        self.assertEqual((result.total, result.count), (330000, 3))


class LegacyEmptyKeyTest(TempDataDirMixin, unittest.TestCase):
    """Dữ liệu cũ có thể có danh mục chỉ gồm '-' (hợp lệ trước khi có khoá không dấu)."""

    def test_list_and_summary_still_work(self):
        seed(self.data_file, [make_expense(1, 100, "---"), make_expense(2, 200, "x")])
        store = JsonStore(self.data_file)
        self.assertEqual(list_expenses(store).total, 300)
        self.assertEqual(list_expenses(store, "x").total, 200)
        self.assertEqual(
            [(c.category, c.total) for c in summarize(store).categories], [("x", 200), ("---", 100)]
        )
        self.assertEqual(add_expense(store, "50", "x", "").category, "x")


if __name__ == "__main__":
    unittest.main()
