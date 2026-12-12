"""T037 / FR-014: lỗi cú pháp lệnh được báo bằng tiếng Việt."""

import json
import unittest

from tests.helpers import TempDataDirMixin, run_cli

ENGLISH = [
    "the following arguments are required",
    "invalid choice",
    "unrecognized arguments",
    "expected one argument",
    "choose from",
]

CASES = [
    ([], ["thiếu tham số bắt buộc"]),
    (["nope"], ["lệnh con không hợp lệ", "add"]),
    (["list", "--abc"], ["tham số không nhận ra: --abc"]),
    (["add", "1000", "x", "-n"], ["cần một giá trị"]),
]


class VietnameseUsageMessagesTest(TempDataDirMixin, unittest.TestCase):
    def test_json_and_stderr_messages(self):
        for argv, expected in CASES:
            with self.subTest(argv=argv):
                code, out, err = run_cli([*argv, "--json"], self.data_file)
                self.assertEqual(code, 2)
                message = json.loads(out)["error"]["message"]
                for text in (message, err):
                    for fragment in expected:
                        self.assertIn(fragment, text)
                    for english in ENGLISH:
                        self.assertNotIn(english, text)


if __name__ == "__main__":
    unittest.main()
