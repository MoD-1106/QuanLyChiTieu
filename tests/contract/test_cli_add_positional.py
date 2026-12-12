"""T032: danh mục vị trí cho `add` (contracts/cli.md, mục `add`)."""

import json
import unittest

from tests.helpers import TempDataDirMixin, run_cli, run_subprocess


def _strip_volatile(expense):
    return {k: v for k, v in expense.items() if k not in ("id", "created_at")}


class PositionalCategoryTest(TempDataDirMixin, unittest.TestCase):
    def test_positional_equals_option(self):
        code, out, err = run_cli(["add", "80000", "Đi Lại", "--json"], self.data_file)
        self.assertEqual(code, 0, err)
        positional = json.loads(out)["expense"]
        self.assertEqual(positional["category"], "đi lại")
        _, out, _ = run_cli(["add", "80000", "-c", "Đi Lại", "--json"], self.data_file)
        self.assertEqual(_strip_volatile(positional), _strip_volatile(json.loads(out)["expense"]))

    def test_positional_with_note_text(self):
        code, out, err = run_cli(["add", "280000", "Ăn uống", "--note", "bún bò"], self.data_file)
        self.assertEqual(code, 0, err)
        self.assertIn("280.000 đ | ăn uống | bún bò", out)

    def test_positional_via_subprocess(self):
        proc = run_subprocess(["add", "80000", "đi lại", "--json"], self.data_file)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["expense"]["category"], "đi lại")


class PositionalCategoryErrorTest(TempDataDirMixin, unittest.TestCase):
    def setUp(self):
        super().setUp()
        run_cli(["add", "1000", "-c", "x"], self.data_file)
        self.before = self.read_bytes()

    def _assert_json_error(self, argv, exit_code, error_code):
        code, out, err = run_cli([*argv, "--json"], self.data_file)
        self.assertEqual(code, exit_code, err)
        self.assertEqual(json.loads(out)["error"]["code"], error_code)
        self.assertIn("Lỗi:", err)
        self.assertEqual(self.read_bytes(), self.before)

    def test_both_sources_is_usage_error(self):
        self._assert_json_error(["add", "1000", "ăn uống", "-c", "đi lại"], 2, "USAGE_ERROR")
        self._assert_json_error(["add", "1000", "x", "-c", "x"], 2, "USAGE_ERROR")

    def test_no_category_is_usage_error(self):
        self._assert_json_error(["add", "1000"], 2, "USAGE_ERROR")

    def test_negative_amount_with_positional_category(self):
        self._assert_json_error(["add", "-5", "ăn uống"], 1, "INVALID_AMOUNT")

    def test_negative_amount_without_category(self):
        self._assert_json_error(["add", "-5"], 2, "USAGE_ERROR")

    def test_blank_positional_category(self):
        self._assert_json_error(["add", "1000", "   "], 1, "INVALID_CATEGORY")


if __name__ == "__main__":
    unittest.main()
