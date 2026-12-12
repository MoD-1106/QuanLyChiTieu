"""Tiền là số nguyên đơn vị đồng (Hiến pháp, Nguyên tắc III; research.md R4, R7)."""

import re

from .errors import InvalidAmountError

MAX_AMOUNT = 2**53 - 1
_DIGITS = re.compile(r"[0-9]+", re.ASCII)

def format_vnd(amount):
    """280000 -> '280.000 đ'."""
    return f"{amount:,}".replace(",", ".") + " đ"


_MESSAGE = (
    "Số tiền phải là số nguyên dương (đồng), chỉ gồm chữ số, tối đa "
    + format_vnd(MAX_AMOUNT).removesuffix(" đ")
    + "."
)


def is_valid_amount(value):
    """Kiểm tra giá trị đã là số (dùng khi đọc file): đúng kiểu int, không phải bool, trong phạm vi."""
    return type(value) is int and 1 <= value <= MAX_AMOUNT


def parse_amount(text):
    """Chuyển chuỗi người dùng nhập thành int; từ chối mọi thứ không phải chữ số thuần."""
    if not isinstance(text, str):
        raise InvalidAmountError(_MESSAGE)
    stripped = text.strip()
    if not _DIGITS.fullmatch(stripped):
        raise InvalidAmountError(_MESSAGE)
    value = int(stripped)
    if not is_valid_amount(value):
        raise InvalidAmountError(_MESSAGE)
    return value
