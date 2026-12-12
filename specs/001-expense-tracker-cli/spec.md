# Feature Specification: CLI quản lý chi tiêu cá nhân

**Feature Branch**: `001-expense-tracker-cli`

**Created**: 2026-12-12

**Status**: Draft

**Input**: User description: "Xây CLI quản lý chi tiêu cá nhân: thêm khoản chi kèm danh mục và ghi chú, xem danh sách có lọc theo danh mục kèm tổng tiền, tổng hợp theo danh mục sắp giảm dần. Một người dùng, lưu cục bộ. Ngoài phạm vi: sửa/xoá, xuất Excel, biểu đồ."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Ghi một khoản chi (Priority: P1)

Người dùng vừa tiêu tiền và muốn ghi lại ngay từ dòng lệnh: số tiền, danh mục (ví dụ "ăn uống")
và ghi chú tuỳ chọn. Công cụ xác nhận đã lưu và hiển thị lại khoản vừa ghi.

**Why this priority**: Không ghi được khoản chi thì mọi chức năng khác không có dữ liệu.
Riêng chức năng này đã có giá trị: người dùng có sổ ghi chép bền vững.

**Independent Test**: Thêm một khoản chi, đóng công cụ, mở lại và xác nhận dữ liệu vẫn còn
(qua file dữ liệu hoặc đầu ra JSON của lệnh thêm).

**Acceptance Scenarios**:

1. **Given** chưa có khoản chi nào, **When** người dùng thêm khoản 50.000 đồng danh mục
   "ăn uống" ghi chú "phở sáng", **Then** công cụ báo thành công và hiển thị khoản chi với số
   tiền, danh mục, ghi chú, ngày ghi.
2. **Given** bất kỳ trạng thái nào, **When** người dùng thêm khoản chi không có ghi chú,
   **Then** khoản chi được lưu với ghi chú rỗng.
3. **Given** bất kỳ trạng thái nào, **When** người dùng nhập số tiền không hợp lệ (âm, bằng 0,
   có phần thập phân, hoặc không phải số), **Then** công cụ từ chối, không lưu gì, báo lỗi rõ
   ràng và kết thúc với mã lỗi.
4. **Given** chế độ đầu ra máy đọc (`--json`) được bật, **When** người dùng thêm khoản chi,
   **Then** đầu ra là đúng một tài liệu JSON mô tả khoản vừa lưu, số tiền là số nguyên.

---

### User Story 2 - Xem danh sách khoản chi, lọc theo danh mục, kèm tổng (Priority: P2)

Người dùng muốn xem lại các khoản đã chi, có thể chỉ xem một danh mục, và biết tổng số tiền
của các khoản đang hiển thị.

**Why this priority**: Là cách chính để người dùng xem lại dữ liệu đã ghi; cần User Story 1.

**Independent Test**: Chuẩn bị sẵn vài khoản chi ở nhiều danh mục, chạy lệnh xem danh sách có
và không có bộ lọc, đối chiếu các dòng và tổng tiền.

**Acceptance Scenarios**:

1. **Given** có 3 khoản: 50.000 "ăn uống", 200.000 "đi lại", 30.000 "ăn uống", **When** xem
   danh sách không lọc, **Then** cả 3 khoản hiển thị theo thứ tự ghi và tổng là 280.000 đồng.
2. **Given** dữ liệu như trên, **When** lọc theo "ăn uống", **Then** chỉ 2 khoản ăn uống hiển
   thị và tổng là 80.000 đồng.
3. **Given** dữ liệu như trên, **When** lọc theo danh mục không tồn tại, **Then** danh sách
   rỗng, tổng là 0, kết thúc thành công.
4. **Given** chưa có khoản chi nào, **When** xem danh sách, **Then** công cụ báo chưa có dữ
   liệu, tổng là 0, kết thúc thành công.
5. **Given** bật `--json`, **When** xem danh sách, **Then** đầu ra JSON gồm mảng các khoản chi
   và tổng tiền dạng số nguyên.

---

### User Story 3 - Tổng hợp chi tiêu theo danh mục (Priority: P3)

Người dùng muốn biết mình tiêu nhiều nhất vào đâu: mỗi danh mục một dòng với tổng tiền, sắp
từ lớn đến nhỏ.

**Why this priority**: Cung cấp cái nhìn phân tích; hữu ích nhưng phụ thuộc dữ liệu từ P1.

**Independent Test**: Chuẩn bị sẵn khoản chi ở nhiều danh mục, chạy lệnh tổng hợp và kiểm tra
tổng từng danh mục cùng thứ tự giảm dần.

**Acceptance Scenarios**:

1. **Given** có 50.000 + 30.000 "ăn uống" và 200.000 "đi lại", **When** chạy tổng hợp,
   **Then** dòng đầu là "đi lại" 200.000, dòng sau là "ăn uống" 80.000, kèm tổng chung 280.000.
2. **Given** hai danh mục có cùng tổng, **When** chạy tổng hợp, **Then** chúng được sắp theo
   tên danh mục tăng dần để kết quả luôn ổn định.
3. **Given** chưa có khoản chi nào, **When** chạy tổng hợp, **Then** kết quả rỗng, tổng 0,
   kết thúc thành công.
4. **Given** bật `--json`, **When** chạy tổng hợp, **Then** đầu ra JSON gồm mảng danh mục
   (tên, tổng, số khoản) theo đúng thứ tự giảm dần và tổng chung, đều là số nguyên.

---

### Edge Cases

- Danh mục nhập khác nhau về hoa/thường, khoảng trắng, dấu tiếng Việt, hoặc dùng `-`/`_` thay cho
  dấu cách ("Ăn uống", " ăn uống ", "an uong", "an-uong") được coi là cùng một danh mục. Tên hiển
  thị là dạng chuẩn hoá (chữ thường, giữ dấu) của **lần đầu tiên** danh mục đó được nhập.
- Hệ quả của việc bỏ dấu: những từ chỉ khác nhau về dấu ("ăn" và "ân") cũng bị coi là cùng một
  danh mục. Đây là đánh đổi được chấp nhận để gõ không dấu vẫn khớp.
- Danh mục rỗng hoặc chỉ có khoảng trắng bị từ chối.
- Ghi chú và danh mục có tiếng Việt có dấu, emoji, dấu ngoặc kép được lưu và hiển thị nguyên vẹn.
  Ngoại lệ duy nhất: khoảng trắng ở đầu và cuối ghi chú được bỏ đi (`"  phở  "` → `"phở"`);
  khoảng trắng ở giữa giữ nguyên. Danh mục được chuẩn hoá theo mục trên.
- Số tiền rất lớn (ví dụ hàng tỷ đồng) và tổng của nhiều khoản lớn không bị sai số hay tràn.
- File dữ liệu chưa tồn tại: lần dùng đầu tiên tự khởi tạo, không báo lỗi.
- File dữ liệu bị hỏng/không đọc được: công cụ báo lỗi rõ ràng, kết thúc với mã lỗi và
  không ghi đè làm mất dữ liệu cũ.
- Bị ngắt giữa lúc lưu không được để lại file dữ liệu ở trạng thái nửa vời.
- Ở chế độ `--json`, lỗi cũng được trả về dưới dạng JSON có cấu trúc.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Người dùng MUST thêm được một khoản chi gồm số tiền (bắt buộc), danh mục (bắt
  buộc) và ghi chú (tuỳ chọn). Danh mục MUST nhập được theo hai cách tương đương: gõ ngay sau số
  tiền (`add 80000 "đi lại"`) hoặc qua tuỳ chọn có tên (`add 80000 -c "đi lại"`). Thiếu danh mục,
  hoặc dùng cả hai cách cùng lúc, là lỗi cú pháp lệnh.
- **FR-002**: Số tiền MUST là số nguyên dương tính bằng đồng; mọi giá trị khác bị từ chối
  với thông báo lỗi, không làm tròn ngầm.
- **FR-003**: Mỗi khoản chi MUST được gán mã định danh duy nhất và thời điểm ghi tự động.
- **FR-004**: Dữ liệu MUST được lưu bền vững trên máy người dùng và còn nguyên sau khi đóng/mở
  lại công cụ.
- **FR-005**: Người dùng MUST xem được danh sách mọi khoản chi theo thứ tự ghi, kèm tổng tiền
  các khoản đang hiển thị.
- **FR-006**: Người dùng MUST lọc được danh sách theo một danh mục; tổng tiền chỉ tính các
  khoản đã lọc.
- **FR-007**: Người dùng MUST xem được bảng tổng hợp mỗi danh mục một dòng (tên, tổng tiền, số
  khoản), sắp giảm dần theo tổng tiền, hoà thì theo tên tăng dần, kèm tổng chung.
- **FR-008**: So khớp danh mục (khi thêm, lọc và tổng hợp) MUST không phân biệt hoa/thường,
  khoảng trắng, dấu tiếng Việt (kể cả `đ`/`d`), và coi `-`, `_` như dấu cách. Khi thêm một khoản
  chi khớp với danh mục đã có, khoản chi MUST dùng lại tên danh mục đã có.
- **FR-009**: Mọi lệnh MUST hỗ trợ chế độ đầu ra máy đọc `--json`, khi đó đầu ra chỉ gồm
  đúng một tài liệu JSON hợp lệ; số tiền trong JSON là số nguyên.
- **FR-010**: Ở chế độ mặc định, số tiền MUST hiển thị dễ đọc với dấu phân cách hàng nghìn và
  đơn vị đồng (ví dụ `280.000 đ`).
- **FR-011**: Mọi lỗi MUST có thông báo rõ ràng và mã thoát khác 0; thao tác thành công trả
  mã thoát 0.
- **FR-012**: Công cụ MUST không làm mất hoặc hỏng dữ liệu đã có khi gặp lỗi đầu vào, file hỏng
  hoặc bị ngắt giữa chừng.
- **FR-013**: Sửa, xoá khoản chi, xuất Excel và biểu đồ nằm ngoài phạm vi và MUST NOT có trong
  bản này.
- **FR-014**: Mọi thông báo lỗi cho người dùng, kể cả lỗi sai cú pháp lệnh, MUST viết bằng tiếng
  Việt.

### Key Entities

- **Khoản chi (Expense)**: Một lần chi tiêu. Thuộc tính: mã định danh, số tiền (số nguyên
  đồng), danh mục, ghi chú, thời điểm ghi.
- **Danh mục (Category)**: Nhãn phân loại khoản chi, xác định bởi tên đã chuẩn hoá; không quản
  lý riêng mà hình thành từ các khoản chi.
- **Bản tổng hợp danh mục (Category Summary)**: Kết quả tính toán, không lưu: tên danh mục,
  tổng tiền, số khoản.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Người dùng ghi xong một khoản chi bằng một lệnh duy nhất trong dưới 10 giây.
- **SC-002**: Với 10.000 khoản chi, lệnh xem danh sách và tổng hợp trả kết quả trong dưới
  1 giây trên máy cá nhân thông thường.
- **SC-003**: 100% tổng tiền hiển thị khớp chính xác đến từng đồng với tổng cộng thủ công.
- **SC-004**: 100% lệnh ở chế độ `--json` cho đầu ra phân tích được bằng bộ đọc JSON chuẩn,
  kể cả khi lỗi.
- **SC-005**: Không có trường hợp nào mất dữ liệu đã lưu khi gặp đầu vào sai hoặc file hỏng.

## Assumptions

- Chỉ một người dùng trên một máy; không có đăng nhập, phân quyền hay đồng bộ.
- Đơn vị tiền duy nhất là đồng Việt Nam; không hỗ trợ đa tiền tệ.
- Ngày của khoản chi là thời điểm ghi (giờ máy cục bộ); không nhập ngày quá khứ trong bản này.
- Danh mục tự do, không cần tạo trước; danh mục mới hình thành khi khoản chi đầu tiên dùng nó.
- Vị trí lưu dữ liệu mặc định nằm trong thư mục người dùng và có thể đổi bằng tuỳ chọn hoặc
  biến môi trường (phục vụ kiểm thử).
- Số tiền nhập vào là số nguyên thuần (ví dụ `50000`); không yêu cầu hiểu dạng viết tắt như
  `50k` hay có dấu chấm phân cách.
- Ràng buộc kỹ thuật (test-first, chỉ thư viện chuẩn, tiền số nguyên) tuân theo hiến pháp dự án
  và được xử lý ở bước lập kế hoạch.
