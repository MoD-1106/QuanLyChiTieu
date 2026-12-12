import json
import unittest

from tests.helpers import TempDataDirMixin, run_cli, sample_expenses, seed

KEYS = {"id", "amount", "category", "note", "created_at"}


class ListTextTest(TempDataDirMixin, unittest.TestCase):
    def test_rows_and_total(self):
        seed(self.data_file, sample_expenses())
        code, out, err = run_cli(["list"], self.data_file)
        self.assertEqual(code, 0, err)
        for fragment in ["50.000 đ", "200.000 đ", "30.000 đ", "phở sáng", "đi lại"]:
            self.assertIn(fragment, out)
        self.assertIn("Tổng (3 khoản): 280.000 đ", out)

    def test_filtered(self):
        seed(self.data_file, sample_expenses())
        code, out, _ = run_cli(["list", "-c", "ĂN UỐNG"], self.data_file)
        self.assertEqual(code, 0)
        self.assertNotIn("200.000 đ", out)
        self.assertIn("Tổng (2 khoản): 80.000 đ", out)

    def test_empty(self):
        code, out, _ = run_cli(["list"], self.data_file)
        self.assertEqual(code, 0)
        self.assertIn("Chưa có khoản chi nào.", out)
        self.assertIn("Tổng (0 khoản): 0 đ", out)


class ListJsonTest(TempDataDirMixin, unittest.TestCase):
    def test_unfiltered(self):
        seed(self.data_file, sample_expenses())
        code, out, _ = run_cli(["list", "--json"], self.data_file)
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertIs(payload["ok"], True)
        self.assertIsNone(payload["category"])
        self.assertEqual(payload["count"], 3)
        self.assertEqual(payload["total"], 280000)
        self.assertIs(type(payload["total"]), int)
        self.assertTrue(all(set(e) == KEYS for e in payload["expenses"]))

    def test_filtered_category_is_normalized(self):
        seed(self.data_file, sample_expenses())
        _, out, _ = run_cli(["list", "--category", " Ăn Uống ", "--json"], self.data_file)
        payload = json.loads(out)
        self.assertEqual(payload["category"], "ăn uống")
        self.assertEqual([e["id"] for e in payload["expenses"]], [1, 3])
        self.assertEqual(payload["total"], 80000)

    def test_corrupt_file(self):
        self.data_file.write_bytes(b"[]")
        code, out, _ = run_cli(["list", "--json"], self.data_file)
        self.assertEqual(code, 3)
        self.assertEqual(json.loads(out)["error"]["code"], "DATA_FILE_CORRUPT")


if __name__ == "__main__":
    unittest.main()
