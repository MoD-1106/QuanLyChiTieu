---

description: "Danh sách tác vụ cho CLI quản lý chi tiêu cá nhân"
---

# Tasks: CLI quản lý chi tiêu cá nhân

**Input**: Design documents from `/specs/001-expense-tracker-cli/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/cli.md, quickstart.md

**Tests**: BẮT BUỘC theo Hiến pháp, Nguyên tắc I (Test-First). Mỗi nhóm test phải được viết và
chạy thấy **FAIL** trước khi làm tác vụ cài đặt tương ứng. Mọi test chạy bằng lệnh
`python -m unittest discover -s tests -t .`

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- Package `expense_tracker/` và thư mục `tests/` nằm ngay ở thư mục gốc repo (xem plan.md, mục Structure Decision)
- Chỉ dùng thư viện chuẩn Python ≥ 3.10; không có phụ thuộc bên ngoài (Nguyên tắc II)
- Tiền luôn là `int`, đơn vị đồng; cấm dùng `float` ở mọi tầng (Nguyên tắc III)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Khởi tạo khung dự án

- [X] T001 Tạo khung package theo plan.md. Các file `expense_tracker/__init__.py` (đặt `__version__ = "0.1.0"`), `tests/__init__.py`, `tests/unit/__init__.py`, `tests/integration/__init__.py`, `tests/contract/__init__.py` chỉ cần để rỗng
- [X] T002 [P] Tạo các helper dùng chung cho test trong `tests/helpers.py`:
  - `TempDataDirMixin`: mixin cho `unittest.TestCase`, tạo thư mục bằng `tempfile.TemporaryDirectory` trong `setUp`, có thuộc tính `data_file`.
  - `run_cli(argv, data_file=None) -> (exit_code, stdout_str, stderr_str)`: nếu `data_file` khác `None` thì chèn `["--data-file", str(data_file)]` vào **đầu** `argv` (cờ toàn cục phải đứng trước lệnh con, theo contracts/cli.md). Sau đó gọi `expense_tracker.cli.main(full_argv, stdout=io.StringIO(), stderr=io.StringIO())`, import lười bên trong hàm. Không đụng tới biến môi trường `EXPENSE_TRACKER_FILE`.
  - `run_subprocess(args, data_file)`: chạy `[sys.executable, "-m", "expense_tracker", *args]` với `cwd` là thư mục gốc repo, biến môi trường `EXPENSE_TRACKER_FILE=data_file`, giải mã đầu ra bằng UTF-8.
  - `seed(data_file, expenses)`: ghi trực tiếp file JSON phiên bản 1 theo lược đồ trong data-model.md, để test của từng story không phụ thuộc lệnh `add`.
- [X] T003 [P] Tạo `README.md`, ghi rõ yêu cầu Python ≥ 3.10, không cần cài gói nào, cách chạy `python -m expense_tracker` và lệnh chạy test (Hiến pháp, Nguyên tắc II)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Xây phần lõi mà cả ba story đều dùng: lỗi, tiền, danh mục, model, lưu trữ và khung CLI

**⚠️ CRITICAL**: Chưa được bắt đầu story nào trước khi phase này xong

### Tests cho phần nền (viết trước, phải FAIL)

- [X] T004 [P] Viết unit test cho `parse_amount` và `format_vnd` trong `tests/unit/test_money.py`:
  - Nhận các giá trị: `"50000"`, `" 7 "`, `"1"`, `"9007199254740991"`.
  - Từ chối với `InvalidAmountError` (code `INVALID_AMOUNT`): `"0"`, `"-5"`, `"+5"`, `"12.5"`, `"1,000"`, `"5_000"`, `"abc"`, `""`, `"٣"` (chữ số Ả Rập), `"9007199254740992"`.
  - Định dạng: `format_vnd(0) == "0 đ"`, `format_vnd(280000) == "280.000 đ"`, `format_vnd(1234567890) == "1.234.567.890 đ"`.
  - Kiểm tra giá trị trả về có kiểu đúng là `int`.
  - Lỗi ném ra có `code == "INVALID_AMOUNT"` và `exit_code == 1` (kiểm chứng `errors.py`, T008).
  - Phạm vi giá trị theo data-model.md `Expense.amount`.
- [X] T005 [P] Viết unit test cho model trong `tests/unit/test_models.py`:
  - `normalize_category`: `" Ăn  Uống "` → `"ăn uống"`; dạng NFD và NFC của "ăn uống" cho cùng kết quả; `"   "` ném `InvalidCategoryError` với `code == "INVALID_CATEGORY"` và `exit_code == 1`.
  - `Expense.from_dict` / `Expense.to_dict`: đi vòng một bản ghi hợp lệ phải giữ nguyên.
  - Từ chối các bản ghi: thiếu trường; `amount` là `float` (`50000.0`); `amount` là `True`; `amount` bằng 0; `id` không phải `int`; `note` không phải `str`. Lỗi ném ra là `DataFileCorruptError` với `code == "DATA_FILE_CORRUPT"` và `exit_code == 3`.
  - `new_expense` bỏ khoảng trắng đầu/cuối của ghi chú nhưng giữ nguyên phần giữa: `"  phở \"đặc biệt\" 🍜  "` → `"phở \"đặc biệt\" 🍜"`.
  - Các trường được kiểm tra theo data-model.md `Expense.id`, `Expense.amount`, `Expense.category`, `Expense.note`, `Expense.created_at`.
- [X] T006 [P] Viết integration test cho `JsonStore` trong `tests/integration/test_storage.py`:
  - File chưa tồn tại: `load()` trả về dữ liệu rỗng `next_id=1` và không tạo file.
  - `save()` rồi `load()` cho lại đúng dữ liệu, kể cả tiếng Việt, emoji và dấu `"`; file trên đĩa là UTF-8 và không có `\u` escape.
  - `save()` tự tạo thư mục cha nếu chưa có.
  - Các file hỏng sau đều ném `DataFileCorruptError` và nội dung file giữ nguyên từng byte: JSON sai cú pháp, `version` khác 1, `next_id` ≤ id lớn nhất, `id` trùng nhau, `expenses` không phải list.
  - Giả lập lỗi khi ghi (patch `os.replace` để ném `OSError`): file cũ không đổi, không còn sót file tạm, ngoại lệ được chuyển thành `DataFileIOError` với `code == "DATA_FILE_IO"` và `exit_code == 3`.
  - `resolve_data_path(cli_value, env)` chọn đường dẫn theo thứ tự cờ `--data-file` → biến môi trường `EXPENSE_TRACKER_FILE` → mặc định `~/.expense_tracker/expenses.json`.
- [X] T007 [P] Viết contract test cho lỗi cú pháp lệnh trong `tests/contract/test_cli_errors.py`:
  - Dùng `run_cli`: không có lệnh con, hoặc lệnh con không tồn tại → mã thoát 2, stdout rỗng, stderr bắt đầu bằng `Lỗi:`.
  - Dùng `run_cli`: như trên nhưng có thêm `--json` (ví dụ `["nope", "--json"]`) → mã thoát 2, stdout parse được thành `{"ok": false, "error": {"code": "USAGE_ERROR", ...}}`, stderr vẫn có `Lỗi:`.
  - Dùng `run_subprocess` (kiểm chứng `expense_tracker/__main__.py`, T012): chạy `python -m expense_tracker` không có lệnh con → mã thoát 2, stderr giải mã UTF-8 có `Lỗi:`; chạy `python -m expense_tracker nope --json` → stdout là JSON lỗi với `USAGE_ERROR`.
  - Dùng `run_cli` (ngoại lệ `--help` trong contracts/cli.md): `["--help"]` và `["--help", "--json"]` → `main` **trả về** 0 chứ không ném `SystemExit`, trợ giúp (có chữ `usage`) nằm trong `stdout` được truyền vào, stderr rỗng.

### Cài đặt phần nền

- [X] T008 Cài đặt cây lỗi trong `expense_tracker/errors.py`:
  - Lớp gốc `AppError(code, message, exit_code)`.
  - Các lớp con: `InvalidAmountError` (exit 1), `InvalidCategoryError` (exit 1), `UsageError` (exit 2), `DataFileCorruptError` (exit 3), `DataFileIOError` (exit 3).
  - Mã lỗi và mã thoát theo contracts/cli.md.

  Làm cho các kiểm tra `code`/`exit_code` trong T004 (`InvalidAmountError`), T005 (`InvalidCategoryError`, `DataFileCorruptError`), T006 (`DataFileIOError`) và T007 (`UsageError`) PASS
- [X] T009 [P] Cài đặt `parse_amount(text) -> int` và `format_vnd(amount) -> str` trong `expense_tracker/money.py`, dùng regex `^[0-9]+$` (có cờ `re.ASCII`) và giới hạn theo data-model.md `Expense.amount`. Cách làm theo research.md R4 và R7, không đi qua `float`. Làm cho T004 PASS
- [X] T010 [P] Cài đặt trong `expense_tracker/models.py`:
  - `normalize_category`: chuẩn hoá theo data-model.md `Expense.category` (research.md R5).
  - `@dataclass(frozen=True) Expense` cùng `to_dict()` và `from_dict()`. `from_dict()` kiểm tra nghiêm ngặt kiểu và giá trị của data-model.md `Expense.id`, `Expense.amount`, `Expense.category`, `Expense.note`, `Expense.created_at`, và ném `DataFileCorruptError` khi sai.
  - `new_expense(id, amount, category, note, now)`: chuẩn hoá danh mục, `strip` ghi chú theo data-model.md `Expense.note`, định dạng `created_at` theo data-model.md `Expense.created_at` bằng `isoformat(timespec="seconds")`.

  Làm cho T005 PASS
- [X] T011 Cài đặt `resolve_data_path` và `JsonStore(path)` trong `expense_tracker/storage.py`:
  - `load() -> StoreData(next_id, expenses)`: kiểm tra toàn bộ lược đồ file theo mục "Lược đồ file dữ liệu" của data-model.md, bao gồm `next_id` lớn hơn mọi data-model.md `Expense.id` và các `id` không trùng nhau.
  - `save(data)`: ghi file tạm trong cùng thư mục, `flush`, `os.fsync`, rồi `os.replace` (research.md R3); `json.dumps(..., ensure_ascii=False, indent=2)`.
  - Chuyển `OSError` thành `DataFileIOError`.

  Làm cho T006 PASS (phụ thuộc T008, T010)
- [X] T012 Cài đặt khung CLI trong `expense_tracker/cli.py`, và tạo `expense_tracker/__main__.py` gọi `sys.exit(main())`:
  - `class _Parser(argparse.ArgumentParser)`: ghi đè `error()` để ném `UsageError`.
  - `build_parser()`: cờ toàn cục `--data-file`; một parser cha chứa `--json` để mọi lệnh con dùng chung; `add_subparsers(dest="command", required=True)`.
  - `main(argv=None, stdout=None, stderr=None) -> int`:
    - Dòng đầu tiên chuẩn hoá đầu vào: `argv = sys.argv[1:] if argv is None else list(argv)`. Mọi bước sau, kể cả kiểm tra `"--json" in argv`, đều dùng biến `argv` này.
    - Khi dùng `sys.stdout`/`sys.stderr` thì gọi `reconfigure(encoding="utf-8")`.
    - Gọi `parse_args(argv)` bên trong `contextlib.redirect_stdout(stdout)`, để trợ giúp của argparse (vốn in thẳng ra `sys.stdout`) đi vào `stdout` được truyền vào.
    - Bắt `SystemExit` từ `parse_args` (chỉ phát sinh từ `-h/--help`, vì `_Parser.error` đã ném `UsageError`) và **trả về** `e.code` (coi `None` là 0), không để `SystemExit` thoát ra khỏi `main`.
    - Bắt `AppError`; nếu `"--json"` có trong `argv` thì in `{"ok": false, "error": {...}}` ra stdout.
    - Luôn in `Lỗi: <message>` ra stderr.
  - Helper `emit_json(obj, stdout)` dùng `ensure_ascii=False`.

  Theo research.md R6 và contracts/cli.md. Làm cho T007 PASS, kể cả phần chạy tiến trình thật qua `__main__.py` và phần `--help` (phụ thuộc T008, T011)

**Checkpoint**: Toàn bộ test của Phase 2 PASS. Phần nền đã sẵn sàng.

---

## Phase 3: User Story 1 - Ghi một khoản chi (Priority: P1) 🎯 MVP

**Goal**: `python -m expense_tracker add AMOUNT -c CATEGORY [-n NOTE] [--json]` lưu bền vững một khoản chi

**Independent Test**: Chạy lệnh `add` với một file dữ liệu tạm. Khoản chi phải nằm trong file và
lệnh in ra đúng định dạng văn bản/JSON. Mở lại file (ở một tiến trình mới) thì dữ liệu vẫn còn.

### Tests for User Story 1 (viết trước, phải FAIL)

- [X] T013 [P] [US1] Viết integration test cho `add_expense(store, amount_text, category, note, now=None)` trong `tests/integration/test_service_add.py`:
  - Khoản đầu tiên có `id=1`, các khoản sau tăng dần; `next_id` được lưu lại sau mỗi lần thêm.
  - Danh mục được chuẩn hoá; ghi chú vắng mặt thành `""`.
  - `created_at` khớp định dạng ISO 8601 có múi giờ, dùng `now` được truyền vào để kết quả xác định.
  - Số tiền hoặc danh mục sai: ném lỗi và file dữ liệu giữ nguyên từng byte.
  - Một instance `JsonStore` mới đọc lại được khoản vừa thêm.
- [X] T014 [P] [US1] Viết contract test cho lệnh `add` trong `tests/contract/test_cli_add.py`, dựa theo mục `add` của contracts/cli.md:
  - Chế độ văn bản: stdout chứa `Đã thêm khoản chi #1: 50.000 đ | ăn uống | phở sáng`, mã thoát 0.
  - Chế độ văn bản khi ghi chú rỗng: dòng có dạng `Đã thêm khoản chi #<id>: 200.000 đ | đi lại | <created_at>` và không chứa chuỗi `| |` (theo contracts/cli.md).
  - Chế độ `--json`: stdout là đúng một đối tượng `{"ok": true, "expense": {...}}` với đủ 5 khoá, và `amount` có kiểu `int`.
  - Không có `--note` thì `note == ""`.
  - Số tiền sai (`12.5`, `0`, `abc`): mã thoát 1, code `INVALID_AMOUNT` khi có `--json`, file không đổi.
  - Danh mục chỉ có khoảng trắng: mã thoát 1, code `INVALID_CATEGORY`.
  - Thiếu `--category`: mã thoát 2.
  - `add -5 -c x --json`: argparse coi `-5` là tham số vị trí (số âm), nên kết quả là mã thoát 1, stdout là JSON lỗi với code `INVALID_AMOUNT`.
  - File dữ liệu hỏng: mã thoát 3, code `DATA_FILE_CORRUPT`, file giữ nguyên từng byte.
  - Ghi chú `"phở \"đặc biệt\" 🍜"` đi vòng qua JSON vẫn nguyên văn; ghi chú `"  phở  "` được lưu thành `"phở"`.
- [X] T015 [P] [US1] Viết test chạy tiến trình thật trong `tests/contract/test_cli_subprocess.py` (dùng `run_subprocess`):
  - `add 50000 -c "Ăn uống" -n "phở" --json` trả mã thoát 0 và stdout giải mã UTF-8 rồi `json.loads` được.
  - Một tiến trình thứ hai chạy `add` lần nữa thì nhận `id == 2` (dữ liệu được lưu bền vững qua các tiến trình).
  - `add 12.5 -c x` trả mã thoát 1 và stderr có `Lỗi:`.

### Implementation for User Story 1

- [X] T016 [US1] Cài đặt `add_expense` trong `expense_tracker/service.py`: `load` → `parse_amount` → `new_expense(id=next_id, ...)` → nối vào danh sách → `next_id + 1` → `save` → trả về `Expense`. Mọi bước kiểm tra phải xong trước khi `save`, để giữ data-model.md `Expense.id` duy nhất và tăng dần. Làm cho T013 PASS
- [X] T017 [US1] Thêm lệnh con `add` vào `expense_tracker/cli.py`:
  - Tham số: `amount` (vị trí), `-c/--category` (bắt buộc), `-n/--note` (mặc định `""`).
  - Đầu ra văn bản theo contracts/cli.md: `Đã thêm khoản chi #<id>: <format_vnd> | <category> | <note> | <created_at>`; khi ghi chú rỗng thì bỏ hẳn phần `| <note>`.
  - Đầu ra JSON là `{"ok": true, "expense": expense.to_dict()}`.

  Làm cho T014 và T015 PASS

**Checkpoint**: User Story 1 chạy được và đã test độc lập. Đây là MVP.

---

## Phase 4: User Story 2 - Xem danh sách, lọc theo danh mục, kèm tổng (Priority: P2)

**Goal**: `python -m expense_tracker list [-c CATEGORY] [--json]` liệt kê các khoản chi theo thứ tự ghi kèm tổng tiền

**Independent Test**: Dùng helper `seed` ghi sẵn dữ liệu (không cần lệnh `add`), rồi chạy `list`
có và không có `-c`. Đối chiếu các dòng, `count` và `total`.

### Tests for User Story 2 (viết trước, phải FAIL)

- [X] T018 [P] [US2] Viết integration test cho `list_expenses(store, category=None) -> ListResult` trong `tests/integration/test_service_list.py`, với dữ liệu mẫu 50.000 "ăn uống", 200.000 "đi lại", 30.000 "ăn uống":
  - Không lọc: 3 khoản theo thứ tự `id`, tổng 280.000.
  - Lọc `"ĂN UỐNG "`: 2 khoản, tổng 80.000.
  - Lọc danh mục không tồn tại: danh sách rỗng, tổng 0.
  - Không có file dữ liệu: rỗng, tổng 0, và không tạo file.
  - Hai khoản 9.000.000.000.000 đồng cộng lại cho `total` đúng, kiểu `int`.
  - Lọc bằng danh mục rỗng: ném `InvalidCategoryError`.
- [X] T019 [P] [US2] Viết contract test cho lệnh `list` trong `tests/contract/test_cli_list.py`, dựa theo mục `list` của contracts/cli.md:
  - Chế độ văn bản: mỗi khoản chi xuất hiện; có dòng `Tổng (3 khoản): 280.000 đ`.
  - Khi không có khoản nào: in `Chưa có khoản chi nào.` và `Tổng (0 khoản): 0 đ`, mã thoát 0.
  - Chế độ `--json`: không lọc thì `category` là `null`; có lọc thì `category` là giá trị đã chuẩn hoá; có `count`, `total` (kiểu `int`) và `expenses` đủ 5 khoá.
  - File dữ liệu hỏng: mã thoát 3, có JSON lỗi.

### Implementation for User Story 2

- [X] T020 [US2] Cài đặt `ListResult` (dataclass) và `list_expenses` trong `expense_tracker/service.py`:
  - Các trường data-model.md `ListResult.expenses`, `ListResult.count`, `ListResult.total`.
  - Khi lọc, chuẩn hoá từ khoá bằng `normalize_category`, theo data-model.md `Expense.category`.
  - Tổng tiền tính bằng `sum()` trên các giá trị `int`.

  Làm cho T018 PASS
- [X] T021 [US2] Thêm lệnh con `list` vào `expense_tracker/cli.py`:
  - Tham số: `-c/--category` (tuỳ chọn).
  - Đầu ra văn bản: bảng gồm ID, ngày (10 ký tự đầu của `created_at`), danh mục, số tiền (dùng `format_vnd`), ghi chú; sau đó dòng tổng. Khi rỗng thì in `Chưa có khoản chi nào.`
  - Đầu ra JSON là `{"ok": true, "category": ..., "count", "total", "expenses"}`.

  Làm cho T019 PASS

**Checkpoint**: User Story 1 và 2 đều chạy được độc lập.

---

## Phase 5: User Story 3 - Tổng hợp chi tiêu theo danh mục (Priority: P3)

**Goal**: `python -m expense_tracker summary [--json]` in tổng tiền theo từng danh mục, sắp giảm dần

**Independent Test**: Dùng helper `seed` ghi sẵn dữ liệu nhiều danh mục, chạy `summary`, kiểm tra
tổng và số khoản của từng danh mục, thứ tự sắp xếp và tổng chung.

### Tests for User Story 3 (viết trước, phải FAIL)

- [X] T022 [P] [US3] Viết integration test cho `summarize(store) -> SummaryResult` trong `tests/integration/test_service_summary.py`:
  - Với 50.000 + 30.000 "ăn uống" và 200.000 "đi lại": kết quả là `[đi lại 200000 (1 khoản), ăn uống 80000 (2 khoản)]`, tổng 280.000, tổng số khoản 3.
  - Hai danh mục cùng tổng được sắp theo tên tăng dần ("b" đứng trước "c").
  - Không có dữ liệu: danh sách rỗng, tổng 0.
  - Tất cả các tổng đều có kiểu `int`.
- [X] T023 [P] [US3] Viết contract test cho lệnh `summary` trong `tests/contract/test_cli_summary.py`, dựa theo mục `summary` của contracts/cli.md:
  - Chế độ văn bản: dòng "đi lại" đứng trước dòng "ăn uống"; có dòng `Tổng cộng` với `280.000 đ`.
  - Chế độ `--json`: `categories` có các khoá `category`, `count`, `total` và đúng thứ tự; có `count` và `total` ở cấp gốc.
  - Không có dữ liệu: `categories: []`, mã thoát 0.
  - File dữ liệu hỏng: mã thoát 3.

### Implementation for User Story 3

- [X] T024 [US3] Cài đặt `CategorySummary`, `SummaryResult` và `summarize` trong `expense_tracker/service.py`:
  - Gom nhóm theo data-model.md `CategorySummary.category`.
  - Cộng dồn data-model.md `CategorySummary.total` và `CategorySummary.count` bằng `int`.
  - Sắp xếp với khoá `(-total, category)` (FR-007).

  Làm cho T022 PASS
- [X] T025 [US3] Thêm lệnh con `summary` vào `expense_tracker/cli.py`:
  - Đầu ra văn bản: bảng gồm Danh mục, Số khoản, Tổng (dùng `format_vnd`), sau đó dòng `Tổng cộng`.
  - Đầu ra JSON là `{"ok": true, "count", "total", "categories": [...]}`.

  Làm cho T023 PASS

**Checkpoint**: Cả ba user story đều chạy được độc lập.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Kiểm tra hiệu năng, kiểm tra tuân thủ hiến pháp và nghiệm thu

- [X] T026 [P] Viết test hiệu năng trong `tests/integration/test_performance.py` (SC-002): dùng `seed` tạo 10.000 khoản chi, rồi đo bằng `time.perf_counter` rằng `list_expenses`, `summarize` và `run_cli(["list", "--json"])` mỗi cái chạy xong trong dưới 1 giây
- [X] T027 [P] Viết test tuân thủ hiến pháp trong `tests/unit/test_constitution.py`, dùng `ast` duyệt mọi file `expense_tracker/*.py`:
  - Mọi `import` đều thuộc `sys.stdlib_module_names` hoặc là import nội bộ `expense_tracker` (Nguyên tắc II).
  - Trong **mọi** file `expense_tracker/*.py` (gồm cả `cli.py`, `storage.py`) không có lời gọi `float(` hay hằng số kiểu float (Nguyên tắc III: cấm `float` cho tiền ở mọi tầng).
- [X] T028 [P] Viết contract test bảo đảm mọi lệnh con đều có `--json` trong `tests/contract/test_cli_json_all.py`: lặp qua `build_parser()`; với mỗi lệnh con, kiểm tra `--json` có mặt và khi chạy (có dữ liệu `seed`) thì stdout là đúng một tài liệu JSON có `"ok": true` (Nguyên tắc IV, FR-009). Thêm một test khẳng định ngoại lệ đã ghi trong contracts/cli.md: `add --help --json` in trợ giúp dạng văn bản và trả mã thoát 0 (`-h/--help` không thuộc hợp đồng JSON)
- [X] T029 Refactor `expense_tracker/cli.py`: tách các hàm định dạng văn bản (`_print_add`, `_print_list`, `_print_summary`) và bỏ code trùng lặp, chỉ làm khi toàn bộ test vẫn xanh
- [X] T030 Cập nhật `README.md`: thêm ví dụ cho 3 lệnh, bảng mã thoát và mã lỗi (tham chiếu contracts/cli.md), cách đổi vị trí file dữ liệu, và một ví dụ về chuẩn hoá danh mục: gõ `-c "Ăn Uống"` hay `-c " ăn  uống "` đều được lưu và hiển thị thành `ăn uống` (chữ thường, theo spec.md mục Edge Cases và data-model.md `Expense.category`)
- [X] T031 Chạy toàn bộ `python -m unittest discover -s tests -t .`, rồi làm lần lượt 8 kịch bản thủ công trong `specs/001-expense-tracker-cli/quickstart.md` trên PowerShell (và trên bash nếu máy có Git Bash), rồi ghi lại kết quả

---

## Phase 7: Thay đổi yêu cầu, danh mục vị trí cho `add` (FR-001, cập nhật 2026-12-12)

**Purpose**: Cho phép gõ `add AMOUNT CATEGORY` mà không cần `-c`; vẫn giữ `-c` (contracts/cli.md, mục `add`)

- [X] T032 [US1] Viết contract test trong `tests/contract/test_cli_add_positional.py` (phải FAIL trước):
  - `add 80000 "Đi Lại" --json` lưu khoản chi với `category == "đi lại"`, mã thoát 0; kết quả giống hệt khi dùng `-c "Đi Lại"`, trừ `id` và `created_at`.
  - `add 280000 "Ăn uống" --note "bún bò"`: đầu ra văn bản chứa `280.000 đ | ăn uống | bún bò`.
  - `add 1000 "ăn uống" -c "đi lại" --json` và `add 1000 x -c x --json`: mã thoát 2, code `USAGE_ERROR`, file không đổi.
  - `add 1000 --json` (không có danh mục): mã thoát 2, `USAGE_ERROR`.
  - `add -5 "ăn uống" --json`: mã thoát 1, `INVALID_AMOUNT`; `add -5`: mã thoát 2.
  - `add 1000 "   "`: mã thoát 1, `INVALID_CATEGORY`.
  - Một test chạy tiến trình thật: `run_subprocess(["add", "80000", "đi lại", "--json"])` trả mã thoát 0.
- [X] T033 [US1] Cập nhật lệnh con `add` trong `expense_tracker/cli.py`:
  - Thêm tham số vị trí `category` (`nargs="?"`); `-c/--category` đổi `dest="category_opt"` và không còn `required`.
  - Trong `_cmd_add`: có đúng một nguồn danh mục thì dùng nguồn đó; không có hoặc có cả hai thì ném `UsageError`.

  Làm cho T032 PASS, và các test cũ của T014/T015 vẫn PASS
- [X] T034 [P] Cập nhật `README.md` và `specs/001-expense-tracker-cli/quickstart.md`: ví dụ dùng `add 80000 "đi lại"`, có ghi chú rằng `-c` vẫn dùng được

---

## Phase 8: Thay đổi yêu cầu, so khớp bỏ dấu và thông báo lỗi tiếng Việt (FR-008, FR-014, cập nhật 2026-12-12)

**Purpose**: Gõ `an-uong` vẫn khớp `ăn uống`; lỗi cú pháp in bằng tiếng Việt

- [X] T035 [P] [US1] Viết unit test cho `category_key` trong `tests/unit/test_category_key.py` (phải FAIL trước):
  - `"ăn uống"`, `"an-uong"`, `"An_Uong"`, `"  ĂN   UỐNG "` → `"an uong"`.
  - `"đi lại"` → `"di lai"`; NFD và NFC cho cùng khoá.
  - `"---"` và `"   "` ném `InvalidCategoryError`.
- [X] T036 [P] [US1] Viết integration test trong `tests/integration/test_category_matching.py` (phải FAIL trước):
  - **Thêm**: có sẵn `ăn uống`, thêm với `"an-uong"` thì lưu `category == "ăn uống"`; danh mục mới chưa có thì lưu dạng chuẩn hoá của từ khoá nhập.
  - **Lọc**: `list_expenses(store, "an-uong")` trả các khoản `ăn uống`, kèm `result.category == "ăn uống"`; từ khoá không khớp gì thì `result.category` là dạng chuẩn hoá.
  - **Tổng hợp**: dữ liệu cũ có `"di-lai"` (id 2) và `"đi lại"` (id 5) được gộp một dòng, tên hiển thị `"di-lai"` (lấy theo id nhỏ nhất), cộng đủ tổng tiền và số khoản.
- [X] T037 [P] Viết contract test trong `tests/contract/test_cli_messages_vi.py` (phải FAIL trước): với `run_cli`, các lỗi cú pháp sau có `message` (trong JSON) và stderr bằng tiếng Việt, không còn các cụm tiếng Anh `the following arguments are required`, `invalid choice`, `unrecognized arguments`, `expected one argument`:
  - `[]` → chứa `thiếu tham số bắt buộc`.
  - `["nope"]` → chứa `lệnh con không hợp lệ` và `add`.
  - `["list", "--abc"]` → chứa `tham số không nhận ra: --abc`.
  - `["add", "1000", "x", "-n"]` → chứa `cần một giá trị`.
- [X] T038 [US1] Cài đặt `category_key(text)` trong `expense_tracker/models.py`, theo data-model.md `Category.key`. Làm cho T035 PASS
- [X] T039 [US1] Cập nhật `add_expense`, `list_expenses` và `summarize` trong `expense_tracker/service.py`, theo quy tắc dùng khoá ở data-model.md `Category.key`. Làm cho T036 PASS, và các test cũ của US1–US3 vẫn PASS
- [X] T040 Dịch thông báo lỗi argparse trong `_Parser.error` ở `expense_tracker/cli.py`: ánh xạ bằng regex các mẫu `the following arguments are required`, `invalid choice`, `unrecognized arguments`, `expected one argument`, `ambiguous option`, và tiền tố `argument X:`. Mẫu nào không nhận ra thì giữ nguyên. Làm cho T037 PASS
- [X] T041 [P] Cập nhật `README.md` (mục Chuẩn hoá danh mục) và chạy lại toàn bộ test cùng các lệnh thử trong cmd

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: Bắt đầu ngay. T002 và T003 chạy song song sau T001.
- **Foundational (Phase 2)**: Phụ thuộc Phase 1. Các test T004–T007 chạy song song. Phần cài đặt theo chuỗi T008 → (T009 ∥ T010) → T011 → T012. Phase này **chặn mọi story**.
- **User Stories (Phase 3–5)**: Đều chỉ phụ thuộc Phase 2. Test của mỗi story tự ghi dữ liệu bằng `seed`, nên các story có thể làm song song.
- **Polish (Phase 6)**: Phụ thuộc cả ba story.

### User Story Dependencies

- **US1 (P1)**: Sau Phase 2; không phụ thuộc story khác.
- **US2 (P2)**: Sau Phase 2; không cần US1, vì dữ liệu đến từ `seed`.
- **US3 (P3)**: Sau Phase 2; không cần US1 hay US2.
- **Lưu ý file chung**: T016, T020, T024 cùng sửa `expense_tracker/service.py`; T017, T021, T025 cùng sửa `expense_tracker/cli.py`. Nếu làm các story song song, phải ghép code tuần tự ở hai file này.

### Within Each User Story

- Test được viết trước và phải **FAIL** (Red), rồi mới viết code cho PASS (Green), sau đó refactor.
- Service làm trước CLI.
- Story xong và toàn bộ test xanh thì mới chuyển sang story tiếp theo (nếu làm tuần tự).

### Parallel Opportunities

- Phase 1: T002, T003
- Phase 2: T004, T005, T006, T007 (test); T009, T010 (cài đặt)
- US1: T013, T014, T015
- US2: T018, T019
- US3: T022, T023
- Phase 6: T026, T027, T028

---

## Parallel Example: User Story 1

```bash
# Viết đồng thời toàn bộ test của US1 (chạy thấy FAIL):
Task: "Integration test add_expense in tests/integration/test_service_add.py"
Task: "Contract test lệnh add in tests/contract/test_cli_add.py"
Task: "Subprocess test in tests/contract/test_cli_subprocess.py"

# Sau đó cài đặt tuần tự:
Task: "add_expense in expense_tracker/service.py"
Task: "Lệnh con add in expense_tracker/cli.py"
```

## Parallel Example: Phase 2

```bash
Task: "Unit test money in tests/unit/test_money.py"
Task: "Unit test models in tests/unit/test_models.py"
Task: "Integration test storage in tests/integration/test_storage.py"
Task: "Contract test lỗi cú pháp in tests/contract/test_cli_errors.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Làm Phase 1: Setup.
2. Làm Phase 2: Foundational (bắt buộc, chặn mọi story).
3. Làm Phase 3: User Story 1.
4. **Dừng và nghiệm thu**: chạy toàn bộ test và các bước `add` trong quickstart.md.
5. Lúc này đã ghi chép được chi tiêu. Đây là MVP.

### Incremental Delivery

1. Setup + Foundational → phần nền sẵn sàng.
2. Thêm US1 → test → MVP.
3. Thêm US2 (`list`) → test → bàn giao.
4. Thêm US3 (`summary`) → test → bàn giao.
5. Phase 6: polish và nghiệm thu theo quickstart.md.

---

## Notes

- [P] = khác file, không phụ thuộc tác vụ chưa xong
- Nhãn [USx] dùng để truy vết về user story trong spec.md
- Mỗi tác vụ cài đặt chỉ được bắt đầu sau khi test tương ứng đã FAIL (Hiến pháp, Nguyên tắc I)
- Commit sau mỗi cặp test + cài đặt, hoặc sau mỗi nhóm logic
- Ngoài phạm vi (FR-013): sửa/xoá khoản chi, xuất Excel, biểu đồ. Không thêm tác vụ cho các mục này
