"""Nguyên tắc IV / FR-009: mọi lệnh con có --json và xuất đúng một tài liệu JSON."""

import argparse
import json
import unittest

from expense_tracker.cli import build_parser
from tests.helpers import TempDataDirMixin, run_cli, sample_expenses, seed

# Tham số tối thiểu để mỗi lệnh chạy thành công; lệnh mới phải được thêm vào đây.
MINIMAL_ARGS = {
    "add": ["1000", "-c", "x"],
    "list": [],
    "summary": [],
}


def subcommands():
    parser = build_parser()
    action = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction))
    return action.choices


class JsonForAllCommandsTest(TempDataDirMixin, unittest.TestCase):
    def test_every_command_is_listed_here(self):
        self.assertEqual(set(subcommands()), set(MINIMAL_ARGS))

    def test_every_command_has_json_flag(self):
        for name, sub in subcommands().items():
            with self.subTest(command=name):
                self.assertIn("--json", sub._option_string_actions)

    def test_every_command_emits_single_json_document(self):
        seed(self.data_file, sample_expenses())
        for name, extra in MINIMAL_ARGS.items():
            with self.subTest(command=name):
                code, out, err = run_cli([name, *extra, "--json"], self.data_file)
                self.assertEqual(code, 0, err)
                self.assertEqual(out.count("\n"), 1)
                self.assertIs(json.loads(out)["ok"], True)

    def test_help_is_text_even_with_json(self):
        code, out, _ = run_cli(["add", "--help", "--json"])
        self.assertEqual(code, 0)
        self.assertIn("usage", out)
        with self.assertRaises(json.JSONDecodeError):
            json.loads(out)


if __name__ == "__main__":
    unittest.main()
