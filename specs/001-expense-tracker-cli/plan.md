# Implementation Plan: CLI quản lý chi tiêu cá nhân

**Branch**: `001-expense-tracker-cli` | **Date**: 2026-12-12 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Đây là một CLI Python thuần, có ba lệnh con:

- `add`: ghi một khoản chi gồm số tiền nguyên (đơn vị đồng), danh mục đã chuẩn hoá và ghi chú.
- `list`: liệt kê các khoản chi, có thể lọc theo danh mục, kèm tổng tiền.
- `summary`: tổng tiền theo từng danh mục, sắp giảm dần.

Dữ liệu nằm trong một file JSON cục bộ, được ghi nguyên khối (ghi ra file tạm rồi gọi
`os.replace`). Mọi lệnh có thêm chế độ `--json` theo hợp đồng cố định. Mã được phát triển theo
TDD bằng `unittest`, chỉ dùng thư viện chuẩn.

## Technical Context

**Language/Version**: Python ≥ 3.10 (máy phát triển chạy 3.13.7)

**Primary Dependencies**: Chỉ thư viện chuẩn: `argparse`, `json`, `os`, `tempfile`,
`unicodedata`, `datetime`, `dataclasses`, `re`, `pathlib`

**Storage**: Một file JSON UTF-8, mặc định ở `~/.expense_tracker/expenses.json`; có thể đổi bằng
`--data-file` hoặc biến môi trường `EXPENSE_TRACKER_FILE` ([research R2](./research.md))

**Testing**: `unittest`, chạy bằng `python -m unittest discover -s tests -t .`

**Target Platform**: Windows, macOS và Linux, chạy trong terminal; console phải xuất được UTF-8

**Project Type**: cli (một package Python duy nhất)

**Performance Goals**: `list` và `summary` xong trong dưới 1 giây với 10.000 khoản chi (SC-002)

**Constraints**: Không truy cập mạng; không có phụ thuộc bên thứ ba; không dùng `float` cho tiền;
ghi file nguyên khối; khi bật `--json`, stdout chỉ chứa JSON

**Scale/Scope**: Một người dùng; quy mô dự kiến khoảng 10.000 bản ghi; 3 lệnh con

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Nguyên tắc | Kiểm tra | Trước Phase 0 | Sau Phase 1 |
|------------|----------|---------------|-------------|
| I. Test-First | Mỗi tác vụ cài đặt có test viết trước. Toàn bộ test chạy bằng một lệnh `python -m unittest`. `main(argv, stdout, stderr)` nhận luồng xuất làm tham số để test được ([R9](./research.md)) | PASS | PASS |
| II. Chỉ thư viện chuẩn | Danh sách phụ thuộc chỉ gồm module chuẩn. Không có `requirements.txt` hay pytest. Phiên bản tối thiểu ≥ 3.10 được ghi trong quickstart | PASS | PASS |
| III. Tiền số nguyên đồng | `amount: int` phải khớp regex chữ số, có giới hạn trên, kiểm tra kiểu khi đọc file, không làm tròn. JSON xuất số nguyên. Dấu chấm phân cách chỉ xuất hiện ở tầng hiển thị ([R4](./research.md), [R7](./research.md), [data-model](./data-model.md)) | PASS | PASS |
| IV. CLI có `--json` | Cả 3 lệnh con có `--json`. Lỗi có JSON trên stdout và thông điệp trên stderr. Mã thoát được định nghĩa. Hợp đồng ghi ở [contracts/cli.md](./contracts/cli.md) | PASS | PASS |
| Ràng buộc kỹ thuật | Lưu cục bộ, không mạng. UTF-8 qua `ensure_ascii=False` và `reconfigure` ([R6](./research.md)) | PASS | PASS |

Không có vi phạm nào, nên mục Complexity Tracking để trống.

## Project Structure

### Documentation (this feature)

```text
specs/001-expense-tracker-cli/
├── plan.md              # File này
├── research.md          # Phase 0
├── data-model.md        # Phase 1
├── quickstart.md        # Phase 1
├── contracts/
│   └── cli.md           # Phase 1: hợp đồng lệnh và JSON
├── checklists/
│   └── requirements.md
└── tasks.md             # Phase 2 (/speckit-tasks, chưa tạo)
```

### Source Code (repository root)

```text
expense_tracker/
├── __init__.py
├── __main__.py          # Cho phép chạy `python -m expense_tracker` → cli.main()
├── errors.py            # AppError(code, message, exit_code) và các lớp con
├── money.py             # parse_amount(str) -> int, format_vnd(int) -> str
├── models.py            # Expense (dataclass), normalize_category(), kiểm tra bản ghi
├── storage.py           # JsonStore: load() / save() nguyên khối, chọn đường dẫn file
├── service.py           # add_expense(), list_expenses(), summarize()
└── cli.py               # argparse, định dạng văn bản/JSON, main(argv, stdout, stderr) -> int

tests/
├── __init__.py
├── helpers.py           # TempDataDirMixin, run_cli, run_subprocess, seed (T002)
├── unit/
│   ├── test_money.py
│   ├── test_models.py
│   └── test_constitution.py      # kiểm tra import chuẩn và không có float (T027)
├── integration/
│   ├── test_storage.py
│   ├── test_service_add.py       # US1
│   ├── test_service_list.py      # US2
│   ├── test_service_summary.py   # US3
│   └── test_performance.py       # SC-002
└── contract/
    ├── test_cli_errors.py        # lỗi cú pháp, kể cả qua `python -m`
    ├── test_cli_add.py           # US1
    ├── test_cli_subprocess.py    # US1, tiến trình thật
    ├── test_cli_list.py          # US2
    ├── test_cli_summary.py       # US3
    └── test_cli_json_all.py      # mọi lệnh con có --json
```

Test service được tách theo story (mỗi story một file) để các story viết test song song mà không
đụng cùng một file.

**Structure Decision**: Một package `expense_tracker/` đặt ngay ở thư mục gốc (không dùng
layout `src/`). Nhờ vậy `python -m expense_tracker` và `unittest discover` chạy được ngay mà
không cần cài đặt hay chỉnh `PYTHONPATH`. Mã được chia theo tầng:

- `money` và `models`: logic thuần, không có tác dụng phụ.
- `storage`: đọc/ghi file.
- `service`: nghiệp vụ.
- `cli`: giao diện.

Mỗi tầng có test riêng, viết trước khi cài đặt.

## Complexity Tracking

Không có vi phạm hiến pháp nào cần biện minh.
