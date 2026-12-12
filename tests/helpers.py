"""Helper dùng chung cho test (T002)."""

import io
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


class TempDataDirMixin:
    """Tạo thư mục tạm cho mỗi test; `self.data_file` trỏ tới file dữ liệu bên trong."""

    def setUp(self):
        super().setUp()
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp_dir = Path(self._tmp.name)
        self.data_file = self.tmp_dir / "expenses.json"

    def read_bytes(self):
        return self.data_file.read_bytes()


def run_cli(argv, data_file=None):
    """Gọi cli.main trong tiến trình; trả về (exit_code, stdout, stderr)."""
    from expense_tracker import cli

    full_argv = list(argv)
    if data_file is not None:
        full_argv = ["--data-file", str(data_file)] + full_argv
    out, err = io.StringIO(), io.StringIO()
    code = cli.main(full_argv, stdout=out, stderr=err)
    return code, out.getvalue(), err.getvalue()


def run_subprocess(args, data_file):
    """Chạy `python -m expense_tracker` thật; trả về CompletedProcess với text UTF-8."""
    env = dict(os.environ)
    env["EXPENSE_TRACKER_FILE"] = str(data_file)
    return subprocess.run(
        [sys.executable, "-m", "expense_tracker", *args],
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        encoding="utf-8",
        timeout=60,
    )


def make_expense(id, amount, category, note="", created_at="2026-12-12T07:30:00+07:00"):
    return {
        "id": id,
        "amount": amount,
        "category": category,
        "note": note,
        "created_at": created_at,
    }


def seed(data_file, expenses):
    """Ghi thẳng file dữ liệu phiên bản 1 (không qua lệnh add)."""
    expenses = list(expenses)
    next_id = max((e["id"] for e in expenses), default=0) + 1
    Path(data_file).parent.mkdir(parents=True, exist_ok=True)
    Path(data_file).write_text(
        json.dumps({"version": 1, "next_id": next_id, "expenses": expenses}, ensure_ascii=False),
        encoding="utf-8",
    )


def sample_expenses():
    """Dữ liệu mẫu chuẩn trong spec: 50.000 ăn uống, 200.000 đi lại, 30.000 ăn uống."""
    return [
        make_expense(1, 50000, "ăn uống", "phở sáng"),
        make_expense(2, 200000, "đi lại"),
        make_expense(3, 30000, "ăn uống"),
    ]
