"""Model Expense và chuẩn hoá danh mục (data-model.md; research.md R5, R8)."""

import re
import unicodedata
from dataclasses import dataclass
from datetime import datetime

from .errors import DataFileCorruptError, InvalidCategoryError
from .money import is_valid_amount

_WS = re.compile(r"\s+")
_FIELDS = ("id", "amount", "category", "note", "created_at")


def normalize_category(text):
    """NFC -> strip -> gộp khoảng trắng -> casefold. Rỗng thì báo lỗi."""
    if not isinstance(text, str):
        raise InvalidCategoryError("Danh mục không được để trống.")
    normalized = _WS.sub(" ", unicodedata.normalize("NFC", text)).strip()
    normalized = unicodedata.normalize("NFC", normalized.casefold())
    if not normalized:
        raise InvalidCategoryError("Danh mục không được để trống.")
    return normalized


_SEPARATORS = str.maketrans({"-": " ", "_": " ", "đ": "d"})


def category_key(text):
    """Khoá so khớp không dấu (data-model.md Category.key): 'Ăn-Uống' -> 'an uong'."""
    base = normalize_category(text)
    stripped = "".join(
        ch for ch in unicodedata.normalize("NFD", base) if unicodedata.category(ch) != "Mn"
    )
    key = _WS.sub(" ", stripped.translate(_SEPARATORS)).strip()
    if not key:
        raise InvalidCategoryError("Danh mục phải có ít nhất một chữ hoặc số.")
    return key


@dataclass(frozen=True)
class Expense:
    id: int
    amount: int
    category: str
    note: str
    created_at: str

    def to_dict(self):
        return {name: getattr(self, name) for name in _FIELDS}

    @classmethod
    def from_dict(cls, record):
        def bad(reason):
            return DataFileCorruptError(f"File dữ liệu bị hỏng: {reason}.")

        if not isinstance(record, dict):
            raise bad("khoản chi không phải object")
        missing = [f for f in _FIELDS if f not in record]
        if missing:
            raise bad("khoản chi thiếu trường " + ", ".join(missing))
        id_ = record["id"]
        if type(id_) is not int or id_ < 1:
            raise bad("id không hợp lệ")
        if not is_valid_amount(record["amount"]):
            raise bad(f"số tiền không hợp lệ ở khoản #{id_}")
        category = record["category"]
        if not isinstance(category, str):
            raise bad(f"danh mục không hợp lệ ở khoản #{id_}")
        try:
            if normalize_category(category) != category:
                raise bad(f"danh mục chưa chuẩn hoá ở khoản #{id_}")
        except InvalidCategoryError:
            raise bad(f"danh mục rỗng ở khoản #{id_}") from None
        if not isinstance(record["note"], str):
            raise bad(f"ghi chú không hợp lệ ở khoản #{id_}")
        if not isinstance(record["created_at"], str):
            raise bad(f"thời điểm ghi không hợp lệ ở khoản #{id_}")
        return cls(**{f: record[f] for f in _FIELDS})


def new_expense(id, amount, category, note, now):
    """Tạo khoản chi mới: chuẩn hoá danh mục, strip ghi chú, created_at ISO 8601 có múi giờ."""
    if now.tzinfo is None:
        now = now.astimezone()
    return Expense(
        id=id,
        amount=amount,
        category=normalize_category(category),
        note=(note or "").strip(),
        created_at=now.isoformat(timespec="seconds"),
    )
