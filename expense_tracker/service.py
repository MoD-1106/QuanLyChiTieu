"""Nghiệp vụ: thêm, liệt kê, tổng hợp khoản chi.

Danh mục được so khớp theo khoá không dấu `category_key` (data-model.md Category.key); tên hiển
thị là `category` của khoản chi có id nhỏ nhất cùng khoá.
"""

from dataclasses import dataclass
from datetime import datetime

from .errors import InvalidCategoryError
from .money import parse_amount
from .models import category_key, new_expense, normalize_category
from .storage import StoreData


def _key_of(expense):
    """Khoá của khoản chi đã lưu. Dữ liệu cũ có thể có danh mục chỉ gồm '-'/'_' (khoá rỗng),
    khi đó dùng chính tên danh mục làm khoá thay vì báo lỗi lúc đọc."""
    try:
        return category_key(expense.category)
    except InvalidCategoryError:
        return expense.category


def _display_names(expenses):
    """{khoá: tên hiển thị}, lấy theo khoản chi có id nhỏ nhất của mỗi khoá."""
    names = {}
    for e in sorted(expenses, key=lambda e: e.id):
        names.setdefault(_key_of(e), e.category)
    return names


@dataclass(frozen=True)
class ListResult:
    """data-model.md ListResult: expenses theo thứ tự id, count, total (int)."""

    category: str | None
    expenses: list
    count: int
    total: int


def list_expenses(store, category=None):
    key = None if category is None else category_key(category)
    expenses = sorted(store.load().expenses, key=lambda e: e.id)
    label = None
    if key is not None:
        expenses = [e for e in expenses if _key_of(e) == key]
        label = expenses[0].category if expenses else normalize_category(category)
    return ListResult(
        category=label,
        expenses=expenses,
        count=len(expenses),
        total=sum(e.amount for e in expenses),
    )


@dataclass(frozen=True)
class CategorySummary:
    """data-model.md CategorySummary: category, total (int), count (int)."""

    category: str
    total: int
    count: int


@dataclass(frozen=True)
class SummaryResult:
    categories: list
    count: int
    total: int


def summarize(store):
    """Gom theo khoá danh mục; sắp total giảm dần, hoà thì tên tăng dần (FR-007)."""
    expenses = store.load().expenses
    names = _display_names(expenses)
    totals, counts = {}, {}
    for e in expenses:
        key = _key_of(e)
        totals[key] = totals.get(key, 0) + e.amount
        counts[key] = counts.get(key, 0) + 1
    categories = sorted(
        (CategorySummary(names[k], totals[k], counts[k]) for k in totals),
        key=lambda c: (-c.total, c.category),
    )
    return SummaryResult(
        categories=categories,
        count=sum(counts.values()),
        total=sum(totals.values()),
    )


def add_expense(store, amount_text, category, note, now=None):
    """Kiểm tra toàn bộ đầu vào trước khi đọc/ghi file, rồi lưu và trả về Expense mới."""
    amount = parse_amount(amount_text)
    now = now or datetime.now().astimezone()
    key = category_key(category)  # lỗi danh mục được báo trước khi chạm tới file
    data = store.load()
    existing = _display_names(data.expenses).get(key, category)
    expense = new_expense(data.next_id, amount, existing, note, now)
    store.save(StoreData(next_id=data.next_id + 1, expenses=[*data.expenses, expense]))
    return expense
