"""Lưu trữ JSON cục bộ, ghi nguyên khối (research.md R2, R3; data-model.md)."""

import json
import os
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from .errors import DataFileCorruptError, DataFileIOError
from .models import Expense

ENV_VAR = "EXPENSE_TRACKER_FILE"
DEFAULT_PATH = Path.home() / ".expense_tracker" / "expenses.json"
SCHEMA_VERSION = 1


@dataclass
class StoreData:
    next_id: int = 1
    expenses: list = field(default_factory=list)


def resolve_data_path(cli_value, env):
    """Thứ tự ưu tiên: --data-file -> EXPENSE_TRACKER_FILE -> mặc định."""
    if cli_value:
        return Path(cli_value)
    if env.get(ENV_VAR):
        return Path(env[ENV_VAR])
    return DEFAULT_PATH


def _corrupt(reason):
    return DataFileCorruptError(f"File dữ liệu bị hỏng: {reason}.")


class JsonStore:
    def __init__(self, path):
        self.path = Path(path)

    def load(self):
        try:
            raw = self.path.read_bytes()
        except FileNotFoundError:
            return StoreData()
        except OSError as exc:
            raise DataFileIOError(f"Không đọc được file dữ liệu {self.path}: {exc}") from exc
        try:
            doc = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise _corrupt(f"không phải JSON UTF-8 hợp lệ ({self.path})") from exc
        return self._validate(doc)

    @staticmethod
    def _validate(doc):
        if not isinstance(doc, dict):
            raise _corrupt("gốc không phải object")
        if doc.get("version") != SCHEMA_VERSION or type(doc.get("version")) is not int:
            raise _corrupt("phiên bản lược đồ không được hỗ trợ")
        next_id = doc.get("next_id")
        if type(next_id) is not int or next_id < 1:
            raise _corrupt("next_id không hợp lệ")
        records = doc.get("expenses")
        if not isinstance(records, list):
            raise _corrupt("expenses không phải danh sách")
        expenses = [Expense.from_dict(r) for r in records]
        ids = [e.id for e in expenses]
        if len(ids) != len(set(ids)):
            raise _corrupt("có id trùng nhau")
        if ids and next_id <= max(ids):
            raise _corrupt("next_id không lớn hơn mọi id")
        return StoreData(next_id=next_id, expenses=expenses)

    def save(self, data):
        doc = {
            "version": SCHEMA_VERSION,
            "next_id": data.next_id,
            "expenses": [e.to_dict() for e in data.expenses],
        }
        payload = json.dumps(doc, ensure_ascii=False, indent=2).encode("utf-8")
        tmp_name = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                dir=self.path.parent, prefix=".expenses-", suffix=".tmp", delete=False
            ) as tmp:
                tmp_name = tmp.name
                tmp.write(payload)
                tmp.flush()
                os.fsync(tmp.fileno())
            os.replace(tmp_name, self.path)
            tmp_name = None
        except OSError as exc:
            raise DataFileIOError(f"Không ghi được file dữ liệu {self.path}: {exc}") from exc
        finally:
            if tmp_name is not None:
                try:
                    os.unlink(tmp_name)
                except OSError:
                    pass
