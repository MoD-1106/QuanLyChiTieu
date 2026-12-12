import json
import unittest

from tests.helpers import TempDataDirMixin, run_cli, run_subprocess


class UsageErrorTest(TempDataDirMixin, unittest.TestCase):
    def test_usage_errors_text(self):
        for argv in ([], ["nope"]):
            with self.subTest(argv=argv):
                code, out, err = run_cli(argv, self.data_file)
                self.assertEqual(code, 2)
                self.assertEqual(out, "")
                self.assertTrue(err.startswith("Lỗi:"), err)

    def test_usage_errors_json(self):
        for argv in (["--json"], ["nope", "--json"]):
            with self.subTest(argv=argv):
                code, out, err = run_cli(argv, self.data_file)
                self.assertEqual(code, 2)
                payload = json.loads(out)
                self.assertEqual(payload["ok"], False)
                self.assertEqual(payload["error"]["code"], "USAGE_ERROR")
                self.assertTrue(payload["error"]["message"])
                self.assertIn("Lỗi:", err)


class HelpTest(unittest.TestCase):
    def test_help_returns_zero_into_given_stdout(self):
        for argv in (["--help"], ["--help", "--json"]):
            with self.subTest(argv=argv):
                code, out, err = run_cli(argv)
                self.assertEqual(code, 0)
                self.assertIn("usage", out)
                self.assertEqual(err, "")


class MainModuleTest(TempDataDirMixin, unittest.TestCase):
    def test_python_m_without_command(self):
        proc = run_subprocess([], self.data_file)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("Lỗi:", proc.stderr)

    def test_python_m_unknown_command_json(self):
        proc = run_subprocess(["nope", "--json"], self.data_file)
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(json.loads(proc.stdout)["error"]["code"], "USAGE_ERROR")


if __name__ == "__main__":
    unittest.main()
