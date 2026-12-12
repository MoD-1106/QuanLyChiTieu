import unicodedata
import unittest
from datetime import datetime, timedelta, timezone

from expense_tracker.errors import DataFileCorruptError, InvalidCategoryError
from expense_tracker.models import Expense, new_expense, normalize_category

VALID = {
    "id": 1,
    "amount": 50000,
    "category": "ăn uống",
    "note": "phở sáng",
    "created_at": "2026-12-12T07:30:00+07:00",
}


class NormalizeCategoryTest(unittest.TestCase):
    def test_strips_collapses_and_casefolds(self):
        self.assertEqual(normalize_category(" Ăn  Uống "), "ăn uống")

    def test_nfd_and_nfc_are_equal(self):
        nfd = unicodedata.normalize("NFD", "ăn uống")
        nfc = unicodedata.normalize("NFC", "ăn uống")
        self.assertNotEqual(nfd, nfc)
        self.assertEqual(normalize_category(nfd), normalize_category(nfc))
        self.assertEqual(normalize_category(nfd), nfc)

    def test_blank_rejected(self):
        for text in ["", "   ", "\t\n"]:
            with self.subTest(text=repr(text)):
                with self.assertRaises(InvalidCategoryError) as ctx:
                    normalize_category(text)
                self.assertEqual(ctx.exception.code, "INVALID_CATEGORY")
                self.assertEqual(ctx.exception.exit_code, 1)


class ExpenseDictTest(unittest.TestCase):
    def test_round_trip(self):
        self.assertEqual(Expense.from_dict(VALID).to_dict(), VALID)

    def test_rejects_bad_records(self):
        bad_variants = {
            "missing field": {k: v for k, v in VALID.items() if k != "note"},
            "amount float": {**VALID, "amount": 50000.0},
            "amount bool": {**VALID, "amount": True},
            "amount zero": {**VALID, "amount": 0},
            "amount too big": {**VALID, "amount": 2**53},
            "id not int": {**VALID, "id": "1"},
            "id zero": {**VALID, "id": 0},
            "note not str": {**VALID, "note": None},
            "category blank": {**VALID, "category": "  "},
            "category not normalized": {**VALID, "category": "Ăn Uống"},
            "created_at not str": {**VALID, "created_at": 123},
            "not a dict": ["x"],
        }
        for name, record in bad_variants.items():
            with self.subTest(name):
                with self.assertRaises(DataFileCorruptError) as ctx:
                    Expense.from_dict(record)
                self.assertEqual(ctx.exception.code, "DATA_FILE_CORRUPT")
                self.assertEqual(ctx.exception.exit_code, 3)


class NewExpenseTest(unittest.TestCase):
    NOW = datetime(2026, 12, 12, 7, 30, 15, 123456, tzinfo=timezone(timedelta(hours=7)))

    def test_builds_normalized_expense(self):
        e = new_expense(5, 50000, " Ăn Uống ", '  phở "đặc biệt" 🍜  ', self.NOW)
        self.assertEqual(e.id, 5)
        self.assertEqual(e.amount, 50000)
        self.assertEqual(e.category, "ăn uống")
        self.assertEqual(e.note, 'phở "đặc biệt" 🍜')
        self.assertEqual(e.created_at, "2026-12-12T07:30:15+07:00")

    def test_none_note_becomes_empty(self):
        self.assertEqual(new_expense(1, 1, "x", None, self.NOW).note, "")

    def test_naive_now_gets_local_offset(self):
        e = new_expense(1, 1, "x", "", datetime(2026, 1, 2, 3, 4, 5))
        parsed = datetime.fromisoformat(e.created_at)
        self.assertIsNotNone(parsed.tzinfo)


if __name__ == "__main__":
    unittest.main()
