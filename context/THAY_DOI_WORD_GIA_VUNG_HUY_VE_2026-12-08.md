# Nhật ký thay đổi báo cáo Word — Giá vé theo vùng & Hủy vé – Hoàn tiền (2026-12-08)

- File báo cáo: `word/NopBai_DATN_1150070040/NguyenPhuocThinh_1150070040_BaoCaoDATN.docx`
- File sao lưu Word: `word/NopBai_DATN_1150070040/NguyenPhuocThinh_1150070040_BaoCaoDATN.backup_truoc_gia_vung_huy_ve_2026-12-08.docx`
- File draw.io: `word/SmartBus - So do UML va ERD.drawio` (sao lưu: `word/SmartBus - So do UML va ERD.backup_truoc_gia_vung_huy_ve_2026-12-08.drawio`)
- Không xuất PDF, không sửa code/SQL, không commit/push.

## 1. Tóm tắt thay đổi theo vị trí và số trang in (sau khi cập nhật field Word COM)

| Nội dung thay đổi | Vị trí (Mục / Sơ đồ / Bảng mới) | Trang in |
|---|---|---:|
| Thêm đoạn "Cách tính giá vé xe buýt tại TP.HCM" (dẫn chứng 62-8 [23], 72-1 [22], 75 [24]) | Mục 1.1 | 4 |
| Sửa dòng "Tính giá theo chặng" (cột SmartBus) | Bảng 1.2 (Mục 1.1) | 5 |
| Sửa câu giới hạn cuối đoạn "Đóng góp riêng của đề tài" | Mục 1.1 | 5 |
| Thêm yêu cầu chức năng (Hành khách, Quản trị viên) và phi chức năng (mã hóa AES-256-GCM STK) | Mục 2.1 | 10 |
| Thay ảnh sơ đồ Phân rã chức năng | Sơ đồ 2.1 (Mục 2.2.1) | 11 |
| Thay ảnh sơ đồ Use Case tổng quát (đã chỉnh đường nối không cắt oval) | Sơ đồ 2.2 (Mục 2.2.2) | 12 |
| Sửa câu dẫn 2.2.3 (Bảng 2.1–2.11); sửa Bảng 2.3 (mua vé theo vùng) và Bảng 2.9 (% hoàn khi hủy) | Bảng 2.3, Bảng 2.9 (Mục 2.2.3) | 15, 23 |
| Thêm đặc tả Use Case hủy vé & yêu cầu hoàn tiền; xử lý yêu cầu hoàn tiền | Bảng 2.10, Bảng 2.11 (Mục 2.2.3) | 23, 24 |
| Thay ảnh Activity mua vé (đã chỉnh thứ tự luồng `GET gia-chang`) | Sơ đồ 2.5 (Mục 2.2.4) | 28 |
| Sửa câu dẫn 2.2.4 (Sơ đồ 2.3–2.9); thêm Activity hủy vé và yêu cầu hoàn tiền | Sơ đồ 2.9 (Mục 2.2.4) | 32 |
| Sửa câu dẫn 2.2.5 (Sơ đồ 2.10–2.18); đánh lại 2.9–2.16 → 2.10–2.17; thay ảnh Sequence mua vé (đã sửa đè chữ `opt`) | Sơ đồ 2.12 (Mục 2.2.5) | 34 |
| Thêm Sequence hủy vé và xử lý hoàn tiền | Sơ đồ 2.18 (Mục 2.2.5) | 37 |
| Đánh lại lưu đồ 2.17–2.21 → 2.19–2.23; thêm đoạn "Thuật toán tính giá vé lượt theo vùng" (công thức + ví dụ 62-8) và Lưu đồ | Mục 2.3, Sơ đồ 2.24 | 42, 43 |
| Cập nhật câu dẫn và thay 4 ảnh ERD & Class Diagram (đánh lại 2.22–2.25 → 2.25–2.28; đã sửa đè bội số `LoTrinh` trên Class 2) | Sơ đồ 2.25–2.28 (Mục 2.4.1–2.4.2) | 44–47 |
| Sửa câu dẫn 2.4.3 (Bảng 2.12–2.44); đánh lại các bảng CSDL; thêm bảng `MocLoTrinh`, `MucGiaChang`, `YeuCauHuyVe`; thêm cột vào `GiaVe` và `ChiTietDonHang` | Bảng 2.22, 2.30, 2.31, 2.33, 2.39 (Mục 2.4.3) | 51, 53, 53, 54, 57 |
| Đánh lại Bảng 2.40–2.43 → 2.45–2.48 và các câu dẫn; thêm dòng `STALE_REVOCATION` khi hủy vé (Bảng 2.45), bảo vệ STK & thông tin nhận hoàn tiền (Bảng 2.47), nguồn dữ liệu mốc/mức giá 24 tuyến (Bảng 2.48); thêm đoạn "Chính sách hủy vé và hoàn tiền" tham chiếu TT 36/2024 [25] | Mục 2.6, Bảng 2.45–2.48 | 66–72 |
| Bổ sung mô tả 2 chức năng mới + 3 dòng chỗ chèn ảnh màu đỏ `[Chèn ảnh: ...]` | Mục 3.2 | 73, 78, 82, 85 |
| Cập nhật kết quả kiểm thử thực tế (`GiaVeTheoChangTests` 11/11, `HuyVeHoanTienTests` 7/7, `Admin npm test` 6/6, `Server.Tests` 56/60) | Bảng 3.1 (Mục 3.3) | 88 |
| Bổ sung kết quả đạt được và cập nhật giới hạn trong "Hạn chế và hướng phát triển" | Kết luận và hướng phát triển | 91, 92 |
| Thêm 4 tài liệu tham khảo `[22]`–`[25]` | Tài liệu tham khảo | 95 |

## 2. Chi tiết trước / sau các đoạn chữ đã sửa

### Mục 1.1 – Bảng 1.2 (dòng "Tính giá theo chặng", cột SmartBus)
- **Trước:** `Chưa hỗ trợ (áp mức giá cao nhất toàn tuyến)`
- **Sau:** `Hỗ trợ tính giá theo vùng cho vé lượt tuyến không trợ giá có từ 2 mức giá; hành khách chọn điểm lên, điểm xuống; vùng chia đều theo thứ tự mốc lộ trình.`

### Mục 1.1 – Đoạn "Đóng góp riêng của đề tài"
- **Trước:** `So với các hệ thống thương mại, đề tài còn giới hạn ở việc chưa tính giá theo chặng, chưa tích hợp định danh điện tử và thanh toán thật, và chỉ phát hiện chứ chưa chặn tức thời việc quét trùng khi nhiều thiết bị cùng mất mạng.`
- **Sau:** `So với các hệ thống thương mại, đề tài còn giới hạn ở việc ranh giới vùng đang quy ước chia đều theo số mốc lộ trình, hoàn tiền do quản trị viên xử lý thủ công, chưa tích hợp định danh điện tử và thanh toán thật, và chỉ phát hiện chứ chưa chặn tức thời việc quét trùng khi nhiều thiết bị cùng mất mạng.`

### Mục 2.2.3 – Bảng 2.3 (UC-MuaVe-1.3) & Bảng 2.9 (UC-QuanTri-2.10)
- **Trước (Bảng 2.3):** Chỉ chọn tuyến / quét QR dán xe và tính giá toàn tuyến, không có bước chọn chiều, điểm lên/xuống và báo giá chặng.
- **Sau (Bảng 2.3):** Bổ sung mở chi tiết tuyến, chọn chiều và điểm lên/xuống (nếu có giá vùng), gọi `GET /api/Ve/gia-chang`, máy chủ tự tính lại giá khi tạo đơn; thêm AF2 (tuyến 1 mức 61-7, 70-5 hoặc tuyến vòng du lịch DL03, DL04) và EF3 (mốc xuống không nằm sau mốc lên).
- **Trước (Bảng 2.9):** Chỉ quản lý nhóm đối tượng ưu tiên và gán chính sách miễn phí/tính phí cho tuyến.
- **Sau (Bảng 2.9):** Bổ sung cấu hình ô `"% hoàn khi hủy"` (`phanTramHoan`, 0–100%, để trống = không cho hủy) tại trang Biểu giá.

### Mục 2.6.5 – Bảng 2.48 (cũ 2.43), dòng 24 tuyến tính phí
- **Trước:** `Giá vé lấy mức cao nhất của tuyến do chưa tính giá theo chặng.`
- **Sau:** `Hỗ trợ tính giá theo vùng cho các tuyến vé lượt có từ 2 mức giá; các tuyến 61-7, 70-5, DL03 và DL04 giữ đồng giá toàn tuyến.` (kèm dòng mới về mốc lộ trình và mức giá theo vùng của 24 tuyến tính phí).

### Kết luận và hướng phát triển
- **Trước (Đánh giá kết quả đạt được):** `Toàn bộ các luồng cốt lõi từ mua vé mô phỏng, ký số ECDSA P-256...`
- **Sau:** `Toàn bộ các luồng cốt lõi từ mua vé mô phỏng, tính giá vé lượt theo vùng cho các tuyến không trợ giá, hủy vé và xử lý yêu cầu hoàn tiền, ký số ECDSA P-256...`
- **Trước (Hạn chế và hướng phát triển):** `...giá vé 24 tuyến tính phí lấy mức cao nhất toàn tuyến do chưa hỗ trợ tính giá theo chặng; lộ trình chi tiết chưa được nhập thành trạm dừng...`
- **Sau:** `...ranh giới vùng là quy ước chia đều theo số mốc lộ trình do nguồn dữ liệu chưa công bố ranh giới chặng và cự ly từng điểm dừng; hoàn tiền do quản trị viên chuyển khoản thủ công, chưa nối API hoàn tiền của cổng thanh toán; lộ trình chi tiết chưa được nhập thành trạm dừng...`

## 3. Kiểm tra toàn văn & lưu ý
- Số thứ tự **Sơ đồ 2.1–2.28** liên tục, **Bảng 2.1–2.48** liên tục, không có chú thích rỗng, mọi câu tham chiếu trong thân bài đã khớp số mới.
- Tìm kiếm cụm từ cấm/cũ:
  - `"cao nhất toàn tuyến"`: 0 kết quả.
  - `"chưa hỗ trợ tính giá theo chặng"` / `"chưa tính giá theo chặng"`: 0 kết quả.
  - `"đề xuất"`: còn duy nhất 1 chỗ tại Mục 1.1 (`"SmartBus không đề xuất thuật toán mật mã mới mà đóng góp ở cách kết hợp các kỹ thuật chuẩn..."`) — giữ nguyên vì đây là câu khẳng định phạm vi đề tài, không dùng để mô tả chức năng chưa làm.
- Chỗ cần người dùng tự chụp và chèn ảnh giao diện (đánh dấu màu đỏ trong Mục 3.2):
  1. Trang 78 (sau Hình 3.5): Màn hình chi tiết tuyến và chọn chiều, điểm lên – điểm xuống tính giá theo vùng trên ứng dụng hành khách.
  2. Trang 82 (sau Hình 3.9): Màn hình hủy vé (hiển thị tiền hoàn, hạn 15 phút, nhập tài khoản) và màn hình theo dõi Yêu cầu hoàn tiền trên ứng dụng hành khách.
  3. Trang 85 (sau Hình 3.15): Web Admin – Trang Yêu cầu hoàn tiền (danh sách và chi tiết xử lý) và ô cấu hình `"% hoàn khi hủy"` trên trang Biểu giá.
