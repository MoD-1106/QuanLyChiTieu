"""Kiểm tra tuân thủ hiến pháp bằng phân tích tĩnh (Nguyên tắc II và III)."""

import ast
import sys
import unittest
from pathlib import Path

PACKAGE = "expense_tracker"
PACKAGE_DIR = Path(__file__).resolve().parents[2] / PACKAGE


def non_stdlib_imports(source):
    """Trả về các module import không thuộc thư viện chuẩn và không phải import nội bộ."""
    bad = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level > 0:  # import tương đối trong package
                continue
            names = [node.module or ""]
        else:
            continue
        for name in names:
            top = name.split(".")[0]
            if top != PACKAGE and top not in sys.stdlib_module_names:
                bad.append(name)
    return bad


def float_usages(source):
    """Trả về các dòng có gọi float(...) hoặc hằng số kiểu float."""
    lines = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "float":
            lines.append(node.lineno)
        elif isinstance(node, ast.Constant) and type(node.value) is float:
            lines.append(node.lineno)
    return lines


def package_sources():
    files = sorted(PACKAGE_DIR.glob("*.py"))
    assert files, "không tìm thấy file nào trong package"
    return {f.name: f.read_text(encoding="utf-8") for f in files}


class CheckerSelfTest(unittest.TestCase):
    """Bảo đảm các bộ kiểm tra thật sự bắt được vi phạm."""

    def test_detects_third_party_import(self):
        self.assertEqual(non_stdlib_imports("import requests\nimport json\nfrom . import x"), ["requests"])
        self.assertEqual(non_stdlib_imports("from numpy.linalg import norm"), ["numpy.linalg"])

    def test_detects_float(self):
        self.assertEqual(float_usages("a = 1\nb = float('2')\nc = 0.5\nd = 3 // 2"), [2, 3])


class ConstitutionTest(unittest.TestCase):
    def test_stdlib_only(self):
        for name, source in package_sources().items():
            with self.subTest(file=name):
                self.assertEqual(non_stdlib_imports(source), [])

    def test_no_float_anywhere(self):
        for name, source in package_sources().items():
            with self.subTest(file=name):
                self.assertEqual(float_usages(source), [])


if __name__ == "__main__":
    unittest.main()
