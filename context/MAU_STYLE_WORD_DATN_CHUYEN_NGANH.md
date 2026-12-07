# CONTEXT MẪU: QUY CHUẨN STYLE BÁO CÁO WORD & SƠ ĐỒ ĐỒ ÁN CNTT

> **Chỉ thị bắt buộc dành cho AI khi nạp file này:**
> File này **chỉ quy định chuẩn trình bày (style)** cho báo cáo Word, bảng biểu và sơ đồ kỹ thuật — **không chứa cấu trúc chương mục cố định của bất kỳ đồ án nào**.
>
> **Bước 1 (Bắt buộc trước khi viết/vẽ):** Nếu người dùng chưa cung cấp, AI **phải hỏi và yêu cầu người dùng nạp**:
> 1. **Cấu trúc / Đề cương báo cáo** (danh sách các chương, mục, tiểu mục theo mẫu của trường/khoa).
> 2. **Thông tin dự án & trang bìa** (tên đề tài, trường/khoa, sinh viên, MSSV, lớp, GVHD, năm).
> 3. **Tài liệu nghiệp vụ / Mã nguồn / Schema CSDL** (để viết đặc tả, bảng cấu trúc DB và vẽ sơ đồ chính xác theo dự án thực tế).
> 4. **Quy định riêng của trường/khoa** (nếu có khác biệt về lề, cỡ chữ hoặc kiểu trích dẫn).

---

## 1. Quy chuẩn định dạng Word chung
- **Khổ giấy**: A4 (`210 × 297 mm`), đóng gáy bên trái (lề mặc định chuẩn: Trái `3.0–3.5 cm`, Phải `2.0 cm`, Trên `2.5 cm`, Dưới `2.5 cm` — điều chỉnh nếu quy định khoa yêu cầu khác).
- **Font chữ duy nhất toàn văn bản**: **Times New Roman** (áp dụng đồng nhất cho `Normal`, mọi cấp `Heading`, bảng biểu, chú thích, `Header`, `Footer` và toàn bộ sơ đồ).
- **Màu chữ**: **100% màu đen `#000000`** (kể cả tiêu đề chương, tiêu đề mục, tiêu đề bảng/hình; không dùng màu xanh dương mặc định của Word). Chỉ logo trường và ảnh chụp giao diện thực tế giữ màu.
- **Cỡ chữ & Giãn dòng**:
  - **Trang bìa / Bìa lót**: Tên trường/Đồ án/Ngành `Bold 16pt`; Khoa & thông tin SV/GVHD `Bold 14pt`; **Tên đề tài** `Bold 18–30pt` (cân theo độ dài để chia 2–3 dòng đẹp); địa danh – tháng năm `Bold 13pt`.
  - **Tiêu đề cấp 1 (Chương / Mở đầu / Kết luận / Tài liệu tham khảo)**: `Bold, IN HOA, 16pt, #000000`.
  - **Tiêu đề cấp 2 (`1.1.`, `2.1.`...)**: `Bold, 13pt, #000000`.
  - **Tiêu đề cấp 3 (`1.1.1.`...)**: `Bold + Italic, 13pt, #000000`.
  - **Nội dung chính**: `13pt`, giãn dòng `1.3`–`1.5`, căn đều hai bên (`justify`), thụt đầu dòng đoạn văn `1 cm`.
  - **Header / Footer**: `11pt` (Header: tên đề tài canh trái, tên GVHD canh phải; Footer: tên SV canh trái, số trang canh phải). Đánh số trang bắt đầu từ `1` ở trang đầu tiên của phần Mở đầu; các trang đầu (bìa, lời cảm ơn, mục lục, danh mục...) không đánh số trang.
  - **Trang nhận xét GVHD / GVPB**: Dòng chấm `.....` phải kéo dài đều hết chiều rộng trang.

---

## 2. Quy chuẩn viết văn & Danh sách (Bullet)
- **Phần Mở đầu & Giải thích chuyên sâu**: Viết thành **đoạn văn xuôi liền mạch**, văn phong học thuật rõ ràng, không tách toàn bộ thành danh sách gạch đầu dòng.
- **Quy tắc dùng Bullet**:
  - **Nội dung dài (≥ 2 câu hoặc giải thích chi tiết)**: Viết dạng **đoạn văn xuôi** (không dùng dấu chấm đầu dòng).
  - **Danh sách các ý ngắn gọn**: Chỉ dùng **2 cấp bullet chuẩn**:
    - Cấp 1: Chấm đen (`•`)
    - Cấp 2: Chấm trắng (`◦`)
- **Chú thích ảnh / bảng / sơ đồ**: **KHÔNG thêm dòng `"Nguồn: Tác giả..."`** bên dưới bảng, hình hay bên trong file vẽ sơ đồ.
- **Bản sao lưu an toàn**: Luôn tạo file backup trước khi chỉnh sửa hàng loạt trên file `.docx`.

---

## 3. Quy chuẩn 3 Danh mục tự động trong Word (`Custom Table of Contents`)
Tách biệt hoàn toàn **Sơ đồ – Hình – Bảng** bằng **3 Paragraph Style riêng** (đặt tên ASCII không dấu để tương thích mọi phiên bản Word) và chèn trường native Word `TOC \h \z \t "<TênStyle>,1"` kết hợp bật `<w:updateFields w:val="true"/>`:

1. **`DANH MỤC SƠ ĐỒ`** → Style **`DanhMucSoDo`** (`Sơ đồ X.Y. ...`):
   - Chỉ gán cho các **sơ đồ kỹ thuật & lưu đồ** (Phân rã chức năng, Use Case, Activity, Sequence, Lưu đồ thuật toán, Kiến trúc/Deployment, ERD, Class Diagram, Database Diagram).
2. **`DANH MỤC HÌNH`** → Style **`DanhMucHinh`** (`Hình X.Y. ...`):
   - Chỉ gán cho **phác thảo giao diện (Wireframe)** và **ảnh chụp màn hình sản phẩm thực tế**.
   - *Tuyệt đối không gán nhầm `DanhMucHinh` cho các sơ đồ kỹ thuật.*
3. **`DANH MỤC BẢNG`** → Style **`DanhMucBang`** (`Bảng X.Y: ...`):
   - Gán cho toàn bộ tiêu đề bảng biểu trong các chương cần liệt kê.
4. Khi hoàn tất chỉnh sửa, chạy cập nhật toàn bộ mục lục (`Update entire table` hoặc `Ctrl + A` → `F9`) để sinh đủ dấu chấm `......` và số trang chính xác.

---

## 4. Quy chuẩn Bảng biểu
- **Định dạng chung**: Nền trắng `#FFFFFF`, viền đen mảnh `#000000`, chữ đen `#000000`, Times New Roman `12pt`, bật `cantSplit` trên từng hàng để không bị ngắt đôi dòng khi qua trang.

### 4.1. Bảng đặc tả Use Case (chuẩn 13 dòng × 2 cột)
Cột trái ~25% bề rộng, cột phải ~75% bề rộng, nền trắng toàn bộ:
1. `Mã use case`
2. `Tên use case`
3. `Mô tả`
4. `Tác nhân`
5. `Mức độ ưu tiên`
6. `Điểm kích hoạt`
7. `Điều kiện tiên quyết` *(danh sách `• ...`)*
8. `Điều kiện sau cùng` *(danh sách `• ...`)*
9. `Luồng chính` *(đánh số `1 ...`, `2 ...`, ...)*
10. `Luồng thay thế` *(`AF1 – ...`, `1a.`, `1a1.`, `→ Quay lại bước ...`)*
11. `Luồng ngoại lệ` *(`EF1 – ...`, `EF2 – ...`)*
12. `Quy tắc nghiệp vụ` *(`BR-<TEN>-01: ...`)*
13. `Yêu cầu nghiệp vụ` *(`NFR-<TEN>-01: ...`)*

### 4.2. Bảng cấu trúc bảng CSDL (3 cột — KHÔNG in đậm)
- Đúng 3 cột: **`Tên cột`** | **`Kiểu dữ liệu`** | **`Ghi chú`**.
- **KHÔNG in đậm bất kỳ cột hay ô nào trong bảng** (kể cả hàng tiêu đề dùng chữ thường `12pt` màu đen).
- **Ghi chú**: Chỉ ghi ngắn gọn khóa chính (`PK`), khóa ngoại (`FK → TenBang(cot)`) hoặc mục đích đặc biệt; các cột đơn giản dễ hiểu **để trống ghi chú** cho thoáng bảng.

---

## 5. Quy chuẩn vẽ sơ đồ (Draw.io `.drawio` → `.png`)
- **Màu sắc & Font**: **100% Đen – Trắng** (`#FFFFFF` nền, `#000000` nét và chữ), font **Times New Roman**, **không có dòng `Nguồn:`**.
- **Ngôn ngữ nhãn**:
  - **Use Case, Activity, Sequence, Lưu đồ thuật toán, Kiến trúc**: Dùng **tiếng Việt nghiệp vụ tự nhiên**, **KHÔNG coding hóa** (tránh viết tên bảng, tên biến, mã hằng, tên file code trong luồng nghiệp vụ).
  - **Class Diagram & ERD**: Dùng đúng tên lớp/bảng, thuộc tính/cột, phương thức và khóa `PK`/`FK` theo mã nguồn & CSDL thực tế.
- **Ký hiệu chuẩn từng loại sơ đồ**:
  - **Sơ đồ phân rã chức năng (BFD)**: Hộp tên hệ thống trên cùng, đường ngang chia xuống phân hệ cấp 1; mỗi phân hệ có trục dọc bên trái rẽ nhánh ngang vào các chức năng con cấp 2.
  - **Activity Diagram**: Dùng **Swimlane** theo từng tác nhân/thành phần, đường nối vuông góc, hình thoi đủ rộng không chạm chữ.
  - **Sequence Diagram**: Dùng đúng ký hiệu **UML BCE** (`Actor`, `Boundary`, `Control`, `Entity`) kèm thanh `Activation bar` khớp đầu mũi tên, khung `alt` (`if/else`) không đè đường sống, chữ trong vòng tròn `Boundary` căn lề trái tránh vạch chữ T (`spacingLeft=14`).
  - **Lưu đồ thuật toán (Flowchart)**: Oval (*Bắt đầu/Kết thúc*), Hình bình hành (*Nhập*), Hình chữ nhật (*Xử lý*), Hình thoi (*Điều kiện Đúng/Sai*), Tờ giấy gập góc `shape=note` (*Xuất*).
  - **Class Diagram**: Chuẩn **3 ngăn** (Tên lớp | Thuộc tính | Phương thức), đường nối vuông góc, chỉ ghi lực lượng **`1`** và **`1..*`**.
  - **ERD**: Dùng **`shape=table`** (mục *Entity Relation*) tách cột `PK`/`FK` và đầu nối chân chim (`ERmandOne` / `ERmany`), định tuyến vuông góc **không cắt ngang bất kỳ bảng nào**.
  - **Phác thảo giao diện (Wireframe)**: Khung điện thoại/màn hình tối giản, ít chữ, thoáng, **tách riêng mỗi màn hình 1 hình độc lập** (không gộp chung nhiều màn hình vào 1 ảnh).
- **Kiểm tra chất lượng trước khi chèn Word**:
  - Khi xuất PNG phải tắt lưới (`grid="0"`), tắt bóng trang (`page="0"`), nền `#FFFFFF` tinh khiết và cắt gọn lề (không dính thanh công cụ).
  - Bắt buộc kiểm tra trực quan từng ảnh đã xuất để đảm bảo **0 đường cắt hộp, 0 chữ bị đè, 0 tràn khung** trước khi chèn vào báo cáo Word.

---

## 6. Quy chuẩn trích dẫn & Tài liệu tham khảo (chuẩn IEEE)
- **Nguyên tắc đánh số**:
  - Đánh số trong ngoặc vuông `[1]`, `[2]`, `[3]`... theo **đúng thứ tự xuất hiện lần đầu trong nội dung báo cáo** (chuẩn IEEE).
  - Trong bài viết trích dẫn dạng `[1]`, `[2], [3]` hoặc `[1]–[3]` đặt ngay trước dấu chấm câu.
  - **Khớp 1-1 tuyệt đối**: Mọi tài liệu liệt kê trong mục `TÀI LIỆU THAM KHẢO` đều phải được trích dẫn ít nhất 1 lần trong bài, và ngược lại không để số trích dẫn mồ côi.
- **Định dạng đoạn trong Word**:
  - Font **Times New Roman**, `13pt`, màu đen `#000000`, căn đều hai bên (`justify`).
  - Dùng **thụt lề treo (Hanging indent = `0.9 cm` / `510` twips)** kèm 1 ký tự Tab sau `[n]` để toàn bộ phần nội dung chữ thẳng hàng dọc.
- **Mẫu trình bày từng loại nguồn (IEEE tiếng Việt)**:
  - **Văn bản pháp lý / Nghị quyết**:
    `[n] Cơ quan ban hành, “Trích yếu tên văn bản,” Số hiệu văn bản, dd/mm/yyyy. [Trực tuyến]. Địa chỉ: <URL>`
  - **Tiêu chuẩn kỹ thuật (RFC / FIPS / ISO)**:
    `[n] Tác giả hoặc Tổ chức, “Tên tiêu chuẩn,” Mã chuẩn, tháng năm. [Trực tuyến]. Địa chỉ: <URL>` *(tên ấn phẩm/tiêu chuẩn độc lập in nghiêng)*.
  - **Tài liệu kỹ thuật trực tuyến (Docs / Bài viết)**:
    `[n] Tác giả hoặc Tổ chức, “Tên trang/bài viết,” Tên bộ tài liệu/nền tảng, phiên bản hoặc ngày. [Trực tuyến]. Địa chỉ: <URL>`
  - **Sách / Giáo trình**:
    `[n] Tác giả, *Tên sách hoặc giáo trình*. Nhà xuất bản / Cơ sở đào tạo, năm.`
- **Yêu cầu chất lượng nguồn**: Ưu tiên nguồn chính thống (công báo nhà nước, NIST, IETF RFC, tài liệu chính thức của công nghệ, giáo trình đại học); **tuyệt đối không bịa URL hoặc bịa tài liệu**.
