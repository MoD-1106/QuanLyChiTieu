import re
import unittest
from datetime import datetime, timedelta, timezone

from expense_tracker.errors import InvalidAmountError, InvalidCategoryError
from expense_tracker.service import add_expense
from expense_tracker.storage import JsonStore
from tests.helpers import TempDataDirMixin

NOW = datetime(2026, 12, 12, 7, 30, 0, tzinfo=timezone(timedelta(hours=7)))
ISO = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$")


class AddExpenseTest(TempDataDirMixin, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.store = JsonStore(self.data_file)

    def test_first_and_next_ids(self):
        e1 = add_expense(self.store, "50000", "Ăn uống", "phở sáng", now=NOW)
        e2 = add_expense(self.store, "200000", "đi lại", None, now=NOW)
        self.assertEqual((e1.id, e2.id), (1, 2))
        self.assertEqual(JsonStore(self.data_file).load().next_id, 3)

    def test_normalizes_and_defaults(self):
        e = add_expense(self.store, " 50000 ", " Ăn  Uống ", None, now=NOW)
        self.assertEqual(e.amount, 50000)
        self.assertEqual(e.category, "ăn uống")
        self.assertEqual(e.note, "")
        self.assertEqual(e.created_at, "2026-12-12T07:30:00+07:00")

    def test_created_at_default_now_is_iso_with_offset(self):
        e = add_expense(self.store, "1", "x", "")
        self.assertRegex(e.created_at, ISO)

    def test_persists_across_store_instances(self):
        e = add_expense(self.store, "50000", "ăn uống", "phở", now=NOW)
        self.assertEqual(JsonStore(self.data_file).load().expenses, [e])

    def test_invalid_input_leaves_file_untouched(self):
        add_expense(self.store, "1000", "x", "", now=NOW)
        before = self.read_bytes()
        with self.assertRaises(InvalidAmountError):
            add_expense(self.store, "12.5", "x", "", now=NOW)
        with self.assertRaises(InvalidCategoryError):
            add_expense(self.store, "100", "   ", "", now=NOW)
        self.assertEqual(self.read_bytes(), before)

    def test_invalid_input_on_missing_file_creates_nothing(self):
        with self.assertRaises(InvalidAmountError):
            add_expense(self.store, "0", "x", "", now=NOW)
        self.assertFalse(self.data_file.exists())


if __name__ == "__main__":
    unittest.main()
