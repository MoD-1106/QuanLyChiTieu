"""SC-002: list và summary với 10.000 khoản chi chạy dưới 1 giây."""

import time
import unittest

from expense_tracker.service import list_expenses, summarize
from expense_tracker.storage import JsonStore
from tests.helpers import TempDataDirMixin, make_expense, run_cli, seed

N = 10_000
LIMIT_SECONDS = 1.0


class PerformanceTest(TempDataDirMixin, unittest.TestCase):
    def setUp(self):
        super().setUp()
        seed(
            self.data_file,
            [make_expense(i, 1000 + i, f"danh mục {i % 25}", f"ghi chú {i}") for i in range(1, N + 1)],
        )
        self.store = JsonStore(self.data_file)

    def _timed(self, fn):
        start = time.perf_counter()
        result = fn()
        return result, time.perf_counter() - start

    def test_list_expenses(self):
        result, elapsed = self._timed(lambda: list_expenses(self.store))
        self.assertEqual(result.count, N)
        self.assertLess(elapsed, LIMIT_SECONDS)

    def test_summarize(self):
        result, elapsed = self._timed(lambda: summarize(self.store))
        self.assertEqual(result.count, N)
        self.assertLess(elapsed, LIMIT_SECONDS)

    def test_cli_list_json(self):
        (code, _, _), elapsed = self._timed(lambda: run_cli(["list", "--json"], self.data_file))
        self.assertEqual(code, 0)
        self.assertLess(elapsed, LIMIT_SECONDS)


if __name__ == "__main__":
    unittest.main()
