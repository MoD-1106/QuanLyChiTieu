import json
import unittest

from tests.helpers import TempDataDirMixin, run_cli

KEYS = {"id", "amount", "category", "note", "created_at"}


class AddTextTest(TempDataDirMixin, unittest.TestCase):
    def test_text_output(self):
        code, out, err = run_cli(["add", "50000", "-c", "Ăn uống", "-n", "phở sáng"], self.data_file)
        self.assertEqual(code, 0, err)
        self.assertIn("Đã thêm khoản chi #1: 50.000 đ | ăn uống | phở sáng", out)
        self.assertEqual(err, "")

    def test_text_output_empty_note(self):
        code, out, _ = run_cli(["add", "200000", "--category", "đi lại"], self.data_file)
        self.assertEqual(code, 0)
        self.assertRegex(out, r"^Đã thêm khoản chi #1: 200\.000 đ \| đi lại \| \d{4}-\d{2}-\d{2}T\S+\n$")
        self.assertNotIn("| |", out)


class AddJsonTest(TempDataDirMixin, unittest.TestCase):
    def test_json_output(self):
        code, out, err = run_cli(["add", "50000", "-c", "ăn uống", "-n", "phở sáng", "--json"], self.data_file)
        self.assertEqual(code, 0, err)
        payload = json.loads(out)
        self.assertIs(payload["ok"], True)
        self.assertEqual(set(payload["expense"]), KEYS)
        self.assertIs(type(payload["expense"]["amount"]), int)
        self.assertEqual(payload["expense"]["amount"], 50000)
        self.assertEqual(payload["expense"]["id"], 1)

    def test_missing_note_is_empty_string(self):
        _, out, _ = run_cli(["add", "1", "-c", "x", "--json"], self.data_file)
        self.assertEqual(json.loads(out)["expense"]["note"], "")

    def test_note_round_trip_and_strip(self):
        _, out, _ = run_cli(["add", "1", "-c", "x", "-n", 'phở "đặc biệt" 🍜', "--json"], self.data_file)
        self.assertEqual(json.loads(out)["expense"]["note"], 'phở "đặc biệt" 🍜')
        _, out, _ = run_cli(["add", "1", "-c", "x", "-n", "  phở  ", "--json"], self.data_file)
        self.assertEqual(json.loads(out)["expense"]["note"], "phở")


class AddErrorTest(TempDataDirMixin, unittest.TestCase):
    def setUp(self):
        super().setUp()
        run_cli(["add", "1000", "-c", "x"], self.data_file)
        self.before = self.read_bytes()

    def test_invalid_amount(self):
        for amount in ["12.5", "0", "abc"]:
            with self.subTest(amount=amount):
                code, out, err = run_cli(["add", amount, "-c", "x"], self.data_file)
                self.assertEqual(code, 1)
                self.assertEqual(out, "")
                self.assertTrue(err.startswith("Lỗi:"))
                code, out, _ = run_cli(["add", amount, "-c", "x", "--json"], self.data_file)
                self.assertEqual(code, 1)
                self.assertEqual(json.loads(out)["error"]["code"], "INVALID_AMOUNT")
                self.assertEqual(self.read_bytes(), self.before)

    def test_negative_amount_is_positional(self):
        code, out, _ = run_cli(["add", "-5", "-c", "x", "--json"], self.data_file)
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)["error"]["code"], "INVALID_AMOUNT")

    def test_blank_category(self):
        code, out, _ = run_cli(["add", "100", "-c", "   ", "--json"], self.data_file)
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)["error"]["code"], "INVALID_CATEGORY")
        self.assertEqual(self.read_bytes(), self.before)

    def test_missing_category_is_usage_error(self):
        code, _, _ = run_cli(["add", "100"], self.data_file)
        self.assertEqual(code, 2)

    def test_corrupt_file(self):
        self.data_file.write_bytes(b"{broken")
        code, out, err = run_cli(["add", "100", "-c", "x", "--json"], self.data_file)
        self.assertEqual(code, 3)
        self.assertEqual(json.loads(out)["error"]["code"], "DATA_FILE_CORRUPT")
        self.assertIn("Lỗi:", err)
        self.assertEqual(self.read_bytes(), b"{broken")


if __name__ == "__main__":
    unittest.main()
