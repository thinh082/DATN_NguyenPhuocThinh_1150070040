# Prompt: chia mục 2.2 thành các mục con (và cập nhật mục 2.4)

Dán nguyên phần dưới đây cho AI (Devin/Claude/Codex) chạy trong repo `DATN_NguyenPhuocThinh_1150070040`.

---

Bạn đang chỉnh file Word báo cáo đồ án tốt nghiệp SmartBus:
`word/NopBai_DATN_1150070040/NguyenPhuocThinh_1150070040_BaoCaoDATN.docx`

## Quy tắc bắt buộc
1. Trước khi sửa, sao lưu file thành `...BaoCaoDATN.backup_truoc_chia_muc_2_2_<ngày>.docx` trong cùng thư mục.
2. Không đổi nội dung, thứ tự hay số hiệu của các sơ đồ, bảng đang có, trừ các việc ghi rõ bên dưới (chuyển Sơ đồ 2.19, 2.20; mục 2.4; dòng chú thích trống sau Bảng 2.41). Không xóa đoạn văn có nội dung.
3. Dùng đúng style có sẵn trong file: tiêu đề mục con dùng style `Heading 3` (giống "2.6.1. ..."), đoạn văn dùng định dạng thân bài như các đoạn khác (thụt đầu dòng 1 cm, canh đều), chú thích sơ đồ dùng style `DanhMucSoDo`, chú thích bảng dùng style `DanhMucBang`.
4. Mỗi mục con có 1–2 câu dẫn ngắn giới thiệu nội dung bên dưới, viết tiếng Việt học thuật, không dùng chữ "đề xuất", chỉ mô tả đúng hệ thống đang có.
5. Tiêu đề mục con không được nằm cuối trang tách khỏi nội dung (bật keep with next).
6. Làm xong: cập nhật Mục lục, Danh mục sơ đồ, Danh mục bảng (Word: Ctrl+A, F9, chọn cập nhật toàn bộ); xuất PDF để kiểm tra.
7. Báo lại danh sách thay đổi: tên mục con, câu dẫn đã thêm, trang bắt đầu.

## Hiện trạng mục 2.2 "Phân tích và thiết kế hệ thống"
Ngay sau tiêu đề 2.2 là các sơ đồ và bảng nối tiếp nhau, chưa có mục con:
- Sơ đồ 2.1. Phân rã chức năng hệ thống SmartBus
- Sơ đồ 2.2. Use Case tổng quát hệ thống SmartBus
- Bảng 2.1 – 2.9: Đặc tả use case (đăng nhập; hồ sơ ưu tiên; mua vé; soát vé ngoại tuyến; đồng bộ; quản trị; xác thực định danh và cấp thẻ miễn phí; sử dụng 134 tuyến miễn phí; nhóm đối tượng ưu tiên và giá vé)
- Sơ đồ 2.3 – 2.8: Activity (đăng nhập; hồ sơ ưu tiên; mua vé; soát vé ngoại tuyến; đồng bộ; quản trị)
- Sơ đồ 2.9 – 2.14: Sequence (cùng 6 chức năng trên)

## Cấu trúc cần tạo cho 2.2
Chèn tiêu đề `Heading 3` và câu dẫn ngay trước nhóm sơ đồ/bảng tương ứng:

| Mục con | Đặt trước | Nội dung câu dẫn (gợi ý) |
| --- | --- | --- |
| 2.2.1. Sơ đồ phân rã chức năng | Sơ đồ 2.1 | Hệ thống được chia thành các nhóm chức năng chính (tài khoản, mạng lưới vận hành, mua vé, soát vé ngoại tuyến, đồng bộ và chống gian lận, báo cáo) như Sơ đồ 2.1. |
| 2.2.2. Sơ đồ Use Case tổng quát | Sơ đồ 2.2 | Ba tác nhân Hành khách, Nhân viên soát vé, Quản trị viên và các ca sử dụng chính được thể hiện trong Sơ đồ 2.2. |
| 2.2.3. Đặc tả Use Case | Bảng 2.1 | Các ca sử dụng chính được đặc tả chi tiết từ Bảng 2.1 đến Bảng 2.9. |
| 2.2.4. Sơ đồ hoạt động | Sơ đồ 2.3 | Luồng xử lý của từng chức năng chính giữa các tác nhân và hệ thống được mô tả bằng sơ đồ hoạt động từ Sơ đồ 2.3 đến Sơ đồ 2.8. |
| 2.2.5. Sơ đồ tuần tự | Sơ đồ 2.9 | Trình tự trao đổi thông điệp giữa ứng dụng, máy chủ và cơ sở dữ liệu được mô tả từ Sơ đồ 2.9 đến Sơ đồ 2.16. |

Viết lại câu dẫn cho tự nhiên nếu cần nhưng giữ đúng số hiệu sơ đồ/bảng.

## Chuyển 2 Sequence từ mục 2.3 sang mục 2.2.5
Hai sơ đồ tuần tự đang nằm lạc trong mục 2.3. Chuyển cả ảnh lẫn chú thích (giữ nguyên ảnh, kích thước) xuống ngay sau Sơ đồ 2.14, rồi đánh số lại chú thích:

| Hiện tại | Sau khi sửa |
| --- | --- |
| Sơ đồ 2.19. Tuần tự xác thực định danh và cấp thẻ đi xe miễn phí (mục 2.3) | Sơ đồ 2.15 (mục 2.2.5, sau Sơ đồ 2.14) |
| Sơ đồ 2.20. Tuần tự sử dụng thẻ miễn phí và soát vé theo phạm vi tuyến (mục 2.3) | Sơ đồ 2.16 (mục 2.2.5, sau Sơ đồ 2.15 mới) |
| Sơ đồ 2.15. Lưu đồ thuật toán ký số ECDSA và sinh mã QR động 30 giây | Sơ đồ 2.17 |
| Sơ đồ 2.16. Lưu đồ thuật toán quét và xác thực mã QR động ngoại tuyến | Sơ đồ 2.18 |
| Sơ đồ 2.17. Lưu đồ thuật toán đồng bộ ngoại tuyến và phát hiện quét trùng | Sơ đồ 2.19 |
| Sơ đồ 2.18. Lưu đồ thuật toán quét mã QR cố định dán xe và mua vé nhanh | Sơ đồ 2.20 |
| Sơ đồ 2.21. Lưu đồ Ví vé QR: 134 tuyến miễn phí và tuyến tính phí | giữ Sơ đồ 2.21 |

- Đổi số bằng cách sửa chữ trong chú thích (chú thích là văn bản thường, không phải trường SEQ). Sau đó cập nhật Danh mục sơ đồ.
- Thân bài hiện không có câu nào nhắc số "Sơ đồ 2.15"–"Sơ đồ 2.21"; vẫn tìm lại toàn bài để chắc chắn, nếu có thì sửa theo số mới.
- Nếu đoạn văn dẫn ngay trước 2 sơ đồ này trong mục 2.3 chỉ để giới thiệu chúng (không có đoạn nào hiện tại), chuyển theo; nếu có đoạn trống thừa còn lại ở chỗ cũ thì xóa.

## Mục 2.4 "Thiết kế cơ sở dữ liệu quan hệ" (làm cùng lúc)
ERD và Class Diagram đã được tách đôi trong `word/SmartBus - So do UML va ERD.drawio` và xuất sẵn ảnh 300 DPI trong `word/diagrams/`:

| Thay | Bằng ảnh | Chú thích mới |
| --- | --- | --- |
| Ảnh Sơ đồ 2.22 (ERD) | `Hinh_ERD_1_NguoiDung_DonHang_Ve.png` | Sơ đồ 2.22. Thực thể kết hợp (ERD) – nhóm người dùng, đơn hàng và vé |
| (chèn mới ngay sau) | `Hinh_ERD_2_VanHanh_SoatVe.png` | Sơ đồ 2.23. Thực thể kết hợp (ERD) – nhóm vận hành và soát vé |
| Ảnh Sơ đồ 2.23 (Class) | `Hinh_Class_1_NguoiDung_DonHang_Ve.png` | Sơ đồ 2.24. Lớp (Class Diagram) – nhóm người dùng, đơn hàng và vé |
| (chèn mới ngay sau) | `Hinh_Class_2_VanHanh_SoatVe.png` | Sơ đồ 2.25. Lớp (Class Diagram) – nhóm vận hành và soát vé |
| Ảnh + chú thích "Sơ đồ 2.24. Cơ sở dữ liệu Database Diagram" | — | Xóa |

- Ảnh dạng dọc (cao hơn rộng): đặt chiều cao tối đa khoảng 20 cm để vừa trang cùng chú thích, giữ tỉ lệ, canh giữa.
- Chia 2.4 thành mục con: 2.4.1. Sơ đồ thực thể kết hợp (trước Sơ đồ 2.22), 2.4.2. Sơ đồ lớp (trước Sơ đồ 2.24), 2.4.3. Cấu trúc các bảng dữ liệu (trước Bảng 2.10), mỗi mục có câu dẫn. Câu dẫn 2.4.1 nêu ERD tách 2 nhóm; bảng Ve xuất hiện ở cả hai sơ đồ, ở sơ đồ 2.23 chỉ vẽ các cột khóa để thể hiện quan hệ với LuotDi và NhatKyQuetVe. Câu dẫn 2.4.3 nêu chi tiết toàn bộ bảng được mô tả từ Bảng 2.10 đến Bảng 2.39.
- Kiểm tra trong bài không còn câu nào nhắc "Sơ đồ 2.24. Cơ sở dữ liệu Database Diagram".

## Xóa dòng chú thích trống ở mục 2.6.3
Ngay sau chú thích "Bảng 2.41: Đánh giá an toàn các thành phần bí mật của hệ thống" có một đoạn rỗng mang style `DanhMucBang` (không có chữ). Xóa đoạn này. Kiểm tra cả bài nếu còn đoạn rỗng style `DanhMucBang`/`DanhMucSoDo`/`DanhMucHinh` thì xóa luôn và liệt kê trong báo cáo.

## Không làm trong lượt này
- Không thay các ảnh sơ đồ khác, không sửa chương 1, 3, mục 2.6.
- Không đổi số các sơ đồ ngoài bảng đánh số lại ở trên.
