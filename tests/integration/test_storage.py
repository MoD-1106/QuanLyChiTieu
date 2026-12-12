import json
import unittest
from pathlib import Path
from unittest import mock

from expense_tracker.errors import DataFileCorruptError, DataFileIOError
from expense_tracker.models import Expense
from expense_tracker.storage import DEFAULT_PATH, JsonStore, StoreData, resolve_data_path
from tests.helpers import TempDataDirMixin, make_expense


class JsonStoreTest(TempDataDirMixin, unittest.TestCase):
    def test_missing_file_loads_empty_and_does_not_create(self):
        data = JsonStore(self.data_file).load()
        self.assertEqual(data.next_id, 1)
        self.assertEqual(data.expenses, [])
        self.assertFalse(self.data_file.exists())

    def test_save_load_round_trip_utf8(self):
        e = Expense.from_dict(make_expense(1, 50000, "ăn uống", 'phở "đặc biệt" 🍜'))
        store = JsonStore(self.data_file)
        store.save(StoreData(next_id=2, expenses=[e]))
        loaded = store.load()
        self.assertEqual(loaded.next_id, 2)
        self.assertEqual(loaded.expenses, [e])
        raw = self.data_file.read_text(encoding="utf-8")
        self.assertIn("ăn uống", raw)
        self.assertIn("🍜", raw)
        self.assertNotIn("\\u", raw)

    def test_save_creates_parent_dirs(self):
        path = self.tmp_dir / "a" / "b" / "expenses.json"
        JsonStore(path).save(StoreData(next_id=1, expenses=[]))
        self.assertTrue(path.exists())

    def _assert_corrupt_untouched(self, content):
        self.data_file.write_bytes(content)
        with self.assertRaises(DataFileCorruptError) as ctx:
            JsonStore(self.data_file).load()
        self.assertEqual(ctx.exception.exit_code, 3)
        self.assertEqual(self.data_file.read_bytes(), content)

    def test_corrupt_files(self):
        good = make_expense(1, 100, "x")
        variants = {
            "bad json": b"{not json",
            "not utf8": b"\xff\xfe\x00garbage",
            "root not object": b"[]",
            "wrong version": json.dumps({"version": 2, "next_id": 1, "expenses": []}).encode(),
            "next_id too small": json.dumps({"version": 1, "next_id": 1, "expenses": [good]}).encode(),
            "next_id not int": json.dumps({"version": 1, "next_id": "2", "expenses": [good]}).encode(),
            "duplicate ids": json.dumps(
                {"version": 1, "next_id": 5, "expenses": [good, good]}
            ).encode(),
            "expenses not list": json.dumps({"version": 1, "next_id": 1, "expenses": {}}).encode(),
            "bad record": json.dumps(
                {"version": 1, "next_id": 2, "expenses": [{**good, "amount": 1.5}]}
            ).encode(),
        }
        for name, content in variants.items():
            with self.subTest(name):
                self._assert_corrupt_untouched(content)

    def test_failed_write_keeps_old_file_and_no_temp_left(self):
        store = JsonStore(self.data_file)
        store.save(StoreData(next_id=1, expenses=[]))
        before = self.data_file.read_bytes()
        e = Expense.from_dict(make_expense(1, 100, "x"))
        with mock.patch("expense_tracker.storage.os.replace", side_effect=OSError("disk full")):
            with self.assertRaises(DataFileIOError) as ctx:
                store.save(StoreData(next_id=2, expenses=[e]))
        self.assertEqual(ctx.exception.code, "DATA_FILE_IO")
        self.assertEqual(ctx.exception.exit_code, 3)
        self.assertEqual(self.data_file.read_bytes(), before)
        self.assertEqual(sorted(p.name for p in self.tmp_dir.iterdir()), ["expenses.json"])

    def test_unreadable_path_is_io_error(self):
        # Đường dẫn là một thư mục -> không đọc được như file
        self.data_file.mkdir()
        with self.assertRaises(DataFileIOError):
            JsonStore(self.data_file).load()


class ResolveDataPathTest(unittest.TestCase):
    def test_cli_value_wins(self):
        self.assertEqual(
            resolve_data_path("a.json", {"EXPENSE_TRACKER_FILE": "b.json"}), Path("a.json")
        )

    def test_env_used_when_no_cli(self):
        self.assertEqual(resolve_data_path(None, {"EXPENSE_TRACKER_FILE": "b.json"}), Path("b.json"))

    def test_default(self):
        self.assertEqual(resolve_data_path(None, {}), DEFAULT_PATH)
        self.assertEqual(DEFAULT_PATH, Path.home() / ".expense_tracker" / "expenses.json")

    def test_empty_env_ignored(self):
        self.assertEqual(resolve_data_path(None, {"EXPENSE_TRACKER_FILE": ""}), DEFAULT_PATH)


if __name__ == "__main__":
    unittest.main()
