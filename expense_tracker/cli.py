"""Giao diện dòng lệnh (contracts/cli.md; research.md R6).

Mỗi lệnh con gọi service rồi trả về (payload, text):
- payload: dict gộp vào {"ok": true, ...} khi có --json;
- text: chuỗi in ra cho người đọc ở chế độ mặc định.
`main` quyết định in cái nào, nên định dạng JSON/văn bản không bị lặp ở từng lệnh.
"""

import argparse
import contextlib
import json
import os
import re
import sys

from . import service
from .errors import AppError, UsageError
from .money import format_vnd
from .storage import JsonStore, resolve_data_path


_ARG_NAMES = {"<command>": "lệnh con"}

# Dịch thông báo lỗi tiếng Anh của argparse sang tiếng Việt (FR-014). Thứ tự quan trọng:
# mẫu cụ thể đứng trước, tiền tố chung "argument X:" đứng cuối.
_TRANSLATIONS = [
    (
        re.compile(r"argument <command>: invalid choice: (?P<v>.+?) \(choose from (?P<c>.+)\)"),
        lambda m: f"lệnh con không hợp lệ: {m['v']} (chọn một trong: {m['c']})",
    ),
    (
        re.compile(r"argument (?P<a>\S+): invalid choice: (?P<v>.+?) \(choose from (?P<c>.+)\)"),
        lambda m: f"tham số {m['a']}: giá trị không hợp lệ {m['v']} (chọn một trong: {m['c']})",
    ),
    (
        re.compile(r"the following arguments are required: (?P<a>.+)"),
        lambda m: "thiếu tham số bắt buộc: "
        + ", ".join(_ARG_NAMES.get(a, a) for a in m["a"].split(", ")),
    ),
    (
        re.compile(r"unrecognized arguments: (?P<a>.+)"),
        lambda m: f"tham số không nhận ra: {m['a']}",
    ),
    (
        re.compile(r"argument (?P<a>\S+): expected one argument"),
        lambda m: f"tùy chọn {m['a']} cần một giá trị",
    ),
    (
        re.compile(r"ambiguous option: (?P<o>\S+) could match (?P<c>.+)"),
        lambda m: f"tùy chọn mơ hồ: {m['o']} có thể là {m['c']}",
    ),
    (
        re.compile(r"argument (?P<a>\S+): (?P<rest>.+)"),
        lambda m: f"tham số {_ARG_NAMES.get(m['a'], m['a'])}: {m['rest']}",
    ),
]


def translate_usage_error(message):
    """Dịch thông báo argparse sang tiếng Việt; mẫu không nhận ra thì giữ nguyên."""
    for pattern, render in _TRANSLATIONS:
        match = pattern.fullmatch(message)
        if match:
            return render(match)
    return message


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise UsageError(f"{translate_usage_error(message)} (xem --help)")


def emit_json(obj, stdout):
    stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- định dạng văn bản


def _table(rows, aligns):
    """Bảng căn cột đơn giản; `aligns` gồm 'l'/'r' cho từng cột."""
    widths = [max(len(r[i]) for r in rows) for i in range(len(aligns))]
    lines = []
    for row in rows:
        cells = [c.rjust(w) if a == "r" else c.ljust(w) for c, w, a in zip(row, widths, aligns)]
        lines.append("  ".join(cells).rstrip())
    return "\n".join(lines) + "\n"


def _print_add(expense):
    parts = [format_vnd(expense.amount), expense.category]
    if expense.note:  # ghi chú rỗng thì bỏ hẳn phần "| note" (contracts/cli.md)
        parts.append(expense.note)
    parts.append(expense.created_at)
    return f"Đã thêm khoản chi #{expense.id}: " + " | ".join(parts) + "\n"


def _print_list(result):
    if result.expenses:
        rows = [["ID", "Ngày", "Danh mục", "Số tiền", "Ghi chú"]]
        rows += [
            [str(e.id), e.created_at[:10], e.category, format_vnd(e.amount), e.note]
            for e in result.expenses
        ]
        body = _table(rows, "rllrl")
    else:
        body = "Chưa có khoản chi nào.\n"
    return body + f"Tổng ({result.count} khoản): {format_vnd(result.total)}\n"


def _print_summary(result):
    rows = [["Danh mục", "Số khoản", "Tổng"]]
    rows += [[c.category, str(c.count), format_vnd(c.total)] for c in result.categories]
    rows.append(["Tổng cộng", str(result.count), format_vnd(result.total)])
    return _table(rows, "lrr")


# ---------------------------------------------------------------- lệnh con


def _pick_category(args):
    """Danh mục lấy từ đúng một nguồn: tham số vị trí hoặc -c (contracts/cli.md, mục add)."""
    if args.category is not None and args.category_opt is not None:
        raise UsageError("chỉ nhập danh mục một lần: hoặc ngay sau số tiền, hoặc qua -c (xem --help)")
    if args.category is None and args.category_opt is None:
        raise UsageError("thiếu danh mục: gõ ngay sau số tiền hoặc dùng -c (xem --help)")
    return args.category if args.category is not None else args.category_opt


def _cmd_add(args, store):
    expense = service.add_expense(store, args.amount, _pick_category(args), args.note)
    return {"expense": expense.to_dict()}, _print_add(expense)


def _cmd_list(args, store):
    result = service.list_expenses(store, args.category)
    payload = {
        "category": result.category,
        "count": result.count,
        "total": result.total,
        "expenses": [e.to_dict() for e in result.expenses],
    }
    return payload, _print_list(result)


def _cmd_summary(args, store):
    result = service.summarize(store)
    payload = {
        "count": result.count,
        "total": result.total,
        "categories": [
            {"category": c.category, "count": c.count, "total": c.total} for c in result.categories
        ],
    }
    return payload, _print_summary(result)


def build_parser():
    parser = _Parser(prog="expense_tracker", description="Quản lý chi tiêu cá nhân.")
    parser.add_argument(
        "--data-file",
        help="Đường dẫn file dữ liệu (mặc định: $EXPENSE_TRACKER_FILE "
        "hoặc ~/.expense_tracker/expenses.json)",
    )
    common = _Parser(add_help=False)
    common.add_argument("--json", action="store_true", help="Xuất kết quả dạng JSON")
    sub = parser.add_subparsers(dest="command", required=True, metavar="<command>")

    add = sub.add_parser("add", parents=[common], help="Thêm một khoản chi")
    add.add_argument("amount", help="Số tiền, số nguyên dương (đồng), ví dụ 50000")
    add.add_argument("category", nargs="?", help="Danh mục (hoặc dùng -c)")
    add.add_argument("-c", "--category", dest="category_opt", metavar="CATEGORY", help="Danh mục")
    add.add_argument("-n", "--note", default="", help="Ghi chú (tuỳ chọn)")
    add.set_defaults(handler=_cmd_add)

    lst = sub.add_parser("list", parents=[common], help="Liệt kê khoản chi, có thể lọc theo danh mục")
    lst.add_argument("-c", "--category", help="Chỉ hiện khoản chi thuộc danh mục này")
    lst.set_defaults(handler=_cmd_list)

    summ = sub.add_parser("summary", parents=[common], help="Tổng hợp theo danh mục, sắp giảm dần")
    summ.set_defaults(handler=_cmd_summary)

    return parser


# ---------------------------------------------------------------- điểm vào


def _reconfigure_utf8(stream):
    reconfigure = getattr(stream, "reconfigure", None)
    if reconfigure is not None:
        try:
            reconfigure(encoding="utf-8")
        except (ValueError, OSError):
            pass


def main(argv=None, stdout=None, stderr=None):
    argv = sys.argv[1:] if argv is None else list(argv)
    if stdout is None:
        stdout = sys.stdout
        _reconfigure_utf8(stdout)
    if stderr is None:
        stderr = sys.stderr
        _reconfigure_utf8(stderr)
    want_json = "--json" in argv
    try:
        try:
            with contextlib.redirect_stdout(stdout):
                args = build_parser().parse_args(argv)
        except SystemExit as exc:  # chỉ phát sinh từ -h/--help
            return 0 if exc.code is None else exc.code
        store = JsonStore(resolve_data_path(args.data_file, os.environ))
        payload, text = args.handler(args, store)
        if args.json:
            emit_json({"ok": True, **payload}, stdout)
        else:
            stdout.write(text)
        return 0
    except AppError as exc:
        if want_json:
            emit_json({"ok": False, "error": exc.to_dict()}, stdout)
        stderr.write(f"Lỗi: {exc.message}\n")
        return exc.exit_code
