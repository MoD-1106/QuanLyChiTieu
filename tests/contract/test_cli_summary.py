import json
import unittest

from tests.helpers import TempDataDirMixin, run_cli, sample_expenses, seed


class SummaryTest(TempDataDirMixin, unittest.TestCase):
    def test_text(self):
        seed(self.data_file, sample_expenses())
        code, out, err = run_cli(["summary"], self.data_file)
        self.assertEqual(code, 0, err)
        self.assertLess(out.index("đi lại"), out.index("ăn uống"))
        total_line = [line for line in out.splitlines() if line.startswith("Tổng cộng")]
        self.assertEqual(len(total_line), 1)
        self.assertIn("280.000 đ", total_line[0])

    def test_json(self):
        seed(self.data_file, sample_expenses())
        code, out, _ = run_cli(["summary", "--json"], self.data_file)
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertIs(payload["ok"], True)
        self.assertEqual(payload["count"], 3)
        self.assertEqual(payload["total"], 280000)
        self.assertEqual(
            payload["categories"],
            [
                {"category": "đi lại", "count": 1, "total": 200000},
                {"category": "ăn uống", "count": 2, "total": 80000},
            ],
        )

    def test_empty(self):
        code, out, _ = run_cli(["summary", "--json"], self.data_file)
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["categories"], [])
        self.assertEqual((payload["count"], payload["total"]), (0, 0))
        code, out, _ = run_cli(["summary"], self.data_file)
        self.assertEqual(code, 0)
        self.assertIn("0 đ", out)

    def test_corrupt_file(self):
        self.data_file.write_bytes(b"nope")
        code, _, err = run_cli(["summary"], self.data_file)
        self.assertEqual(code, 3)
        self.assertIn("Lỗi:", err)


if __name__ == "__main__":
    unittest.main()
