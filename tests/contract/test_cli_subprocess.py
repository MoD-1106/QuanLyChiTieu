import json
import unittest

from tests.helpers import TempDataDirMixin, run_subprocess


class SubprocessAddTest(TempDataDirMixin, unittest.TestCase):
    def test_add_json_persists_across_processes(self):
        p1 = run_subprocess(["add", "50000", "-c", "Ăn uống", "-n", "phở", "--json"], self.data_file)
        self.assertEqual(p1.returncode, 0, p1.stderr)
        first = json.loads(p1.stdout)
        self.assertEqual(first["expense"]["id"], 1)
        self.assertEqual(first["expense"]["category"], "ăn uống")

        p2 = run_subprocess(["add", "1000", "-c", "x", "--json"], self.data_file)
        self.assertEqual(p2.returncode, 0, p2.stderr)
        self.assertEqual(json.loads(p2.stdout)["expense"]["id"], 2)

    def test_invalid_amount_exit_code(self):
        p = run_subprocess(["add", "12.5", "-c", "x"], self.data_file)
        self.assertEqual(p.returncode, 1)
        self.assertIn("Lỗi:", p.stderr)


if __name__ == "__main__":
    unittest.main()
