# Góp ý hội đồng – Checklist sửa (07/12/2026)

Phân loại: **[W]** sửa báo cáo Word, **[C]** sửa/bổ sung code, **[T]** thực nghiệm/đo đạc.
Đánh dấu `[x]` khi đã sửa xong; ghi chú trang/commit sau dấu `→`.

## Tiến độ tổng
- [x] 1. Tổng quan nghiên cứu liên quan [W] → mục 1.1, Bảng 1.2
- [x] 2. Cơ sở chọn tham số bảo mật [W] → mục 1.3, Bảng 1.3
- [ ] 3. Nhiều thiết bị cùng mất mạng [W][T]
- [ ] 4. Cập nhật gói soát vé giữa phiên [C][W] → Word xong (2.6.1, Bảng 2.40), code chưa
- [ ] 5. Xác thực định danh hành khách [C][W] → Word xong (2.6.2), code chưa
- [x] 6. Đánh giá bảo mật toàn hệ thống [W] → 2.6.3, Bảng 2.41
- [ ] 7. Bảo vệ dữ liệu cá nhân [C][W] → Word xong (2.6.4, Bảng 2.42), code chưa
- [ ] 8. Nghiệp vụ chưa hoàn thiện [C][W]
- [x] 9. Chất lượng dữ liệu vận hành [W] → 2.6.5, Bảng 2.43
- [ ] 10. Thiết kế CSDL [W][C][T]
- [ ] 11. Kiểm thử – Test Case chi tiết [W][T]
- [ ] 12. Thống nhất mục tiêu 300 ms / 500 ms [W][T] → đã thống nhất 0,5 giây trong Bảng 2.4; còn đo p95
- [ ] 13. Hình thức Word: thuật ngữ, viết tắt, bảng biểu [W] → viết tắt + Bảng 3.1/3.2 vào danh mục xong; còn chuẩn hóa thuật ngữ
- [ ] 14. Sơ đồ: cỡ chữ, độ phân giải, đồng nhất [W]

## Nhật ký sửa Word (07/12/2026)
File: `word/NopBai_DATN_1150070040/NguyenPhuocThinh_1150070040_BaoCaoDATN.docx`
Bản sao lưu: `...BaoCaoDATN.backup_truoc_bo_sung_ly_thuyet_2026-12-07.docx`
- 1.1: thêm "Các hệ thống và nghiên cứu liên quan", Bảng 1.2, "Đóng góp riêng của đề tài"
- 1.3: thêm "Cơ sở lựa chọn các tham số TOTP" (8 số, 30 s, ±1 bước, lệch 5 phút khi đồng bộ), Bảng 1.3 (4 mục tiêu bảo vệ)
- Mục mới 2.6 (2.6.1–2.6.5), Bảng 2.40–2.43 – bản 2: bỏ hết cột/câu đề xuất, chỉ ghi cách hệ thống xử lý
- Bảng 2.4: "< 300 mili-giây" → "dưới 0,5 giây (500 mili-giây)"
- Danh mục từ viết tắt: 7 → 21 mục
- Bảng 3.1, 3.2: đổi style DanhMucBang để vào danh mục bảng
- Kết luận: bỏ cụm "chưa có chức năng làm mới gói soát vé giữa phiên", thêm câu dẫn chiếu mục 2.6
- Tài liệu tham khảo: thêm [13]–[21] (nối tiếp, chưa sắp lại theo thứ tự xuất hiện)
- Đã cập nhật Mục lục và các danh mục bằng Word
- Chi tiết từng chữ + số trang: `context/THAY_DOI_WORD_2026-12-07.md`

## Việc code bắt buộc (Word bản 2 đã mô tả như đã có – phải làm trước khi bảo vệ)
Nếu không kịp làm mục nào thì báo để xóa dòng tương ứng trong Word.

- [ ] **C1. Nút "Cập nhật gói" trong phiên** → Word: Bảng 2.40 dòng "mua vé sau tải gói", "vé bị khóa" (trang 49)
  - `Client/SoatVeScreen.tsx`: khi đang có phiên và có mạng, gọi lại `GET /api/SoatVe/goi-kiem-tra?phienId=<pack.phienId>`, lưu bằng `luuGoi`, cập nhật `pack`.
  - Máy chủ đã cho gọi lại (mỗi lần tạo `GoiSoatVe` mới); sự kiện của gói cũ vẫn đồng bộ được theo `goiId`.
- [ ] **C2. Từ chối lượt quét sau khi phiên kết thúc** → Bảng 2.40 dòng "đổi ca"
  - `Server/Services/OfflineSyncService.cs`: nếu `session.ketThucLuc != null && scanTime > session.ketThucLuc` thì từ chối.
- [ ] **C3. Khóa thiết bị bị mất** → Bảng 2.40 dòng "thiết bị bị mất"
  - `Server/Controllers/AdminController.cs` `LuuThietBiSoatVe`: hiện trả lỗi 400 nếu thiết bị đang có phiên mở → đổi thành tự kết thúc phiên rồi khóa.
  - `OfflineSyncService`: từ chối đồng bộ nếu `ThietBiSoatVe.trangThai == false`.
- [ ] **C4. Mã hóa số CCCD trong CSDL** → Bảng 2.42 dòng "Số CCCD" (trang 52)
  - Thêm cột mã hóa AES-256-GCM (dùng `MatMaService.MaHoaAes`) + cột băm HMAC-SHA256 để tra cứu; chuyển `UX_NguoiDung_cccd` sang cột băm; script SQL mới `10_...sql` chuyển dữ liệu cũ.
  - Sửa mọi chỗ so sánh `x.cccd == ...`: `XacThucService.cs` dòng 52 (đăng nhập bằng CCCD), 118, 452, 457; `SoatVeService.cs` dòng 296 (tra cứu khẩn cấp); `NguoiDungService.cs` 36, 57, 80, 106.
- [ ] **C5. Che CCCD và SĐT trên Web quản trị** → Bảng 2.42 dòng "Số CCCD", "Số điện thoại"
  - `Admin/src/main.tsx` dòng 223, 231–232, 274 đang hiện đầy đủ; API admin (`NguoiDungService.cs` 36, 57) nên trả dạng che (dùng lại `CheSo` 3/4 cho CCCD, 3/2 cho SĐT).
  - App nhân viên đã che sẵn (tra cứu khẩn cấp) – không cần sửa.

Tùy chọn (Word hiện không nhắc tới, làm thì tăng điểm ý 5 và 7):
- [ ] Admin duyệt ảnh CCCD trước khi cấp thẻ miễn phí (hiện gửi ảnh là được ghi nhận xác thực ngay).
- [ ] Ghi nhật ký mỗi lần tra cứu khẩn cấp.

## Phân nhóm xử lý
**Nhóm A – Bổ sung lý thuyết, sửa Word là chính:** mục 1, 2, 4, 5, 6, 7, 9, 12, 13, 14.
- Lưu ý: mục 4, 5, 7 chỉ viết phương án/chính sách; phần nào chưa có trong code thì ghi rõ "đề xuất" hoặc "hướng phát triển", không mô tả như đã làm.
- Mục 12 cần 1 lần đo thật để chọn con số (300 hay 500 ms).

**Nhóm B – Cần code / thực nghiệm (làm sau):** mục 3, 8, 10, 11.

---

## 1. Tổng quan nghiên cứu liên quan [W]
Góp ý: còn sơ sài, chưa làm nổi bật đóng góp riêng so với hệ thống hiện có.
- [ ] Bảng so sánh: vé giấy, thẻ từ/NFC, QR tĩnh, app vé hiện có tại TP.HCM, hệ thống nước ngoài
- [ ] Tiêu chí so sánh: QR động, soát ngoại tuyến, chống phát lại, ký số, xác thực đối tượng ưu tiên
- [ ] Đoạn kết luận nêu rõ đóng góp riêng của SmartBus

## 2. Cơ sở chọn tham số bảo mật [W]
Code: `MatMaService.XacThucMaTotp(chuKyGiay=30, soChuSo=8, dungSai=1)`.
- [ ] Giải thích chọn 8 chữ số (so với 6), xác suất đoán đúng
- [ ] Giải thích chu kỳ 30 giây (RFC 6238, cân bằng an toàn – trải nghiệm)
- [ ] Giải thích dung sai ±1 bước (lệch giờ giữa điện thoại hành khách và máy soát vé)
- [ ] Tách rõ 4 khả năng:
  - [ ] Chống giả mạo vé → chữ ký ECDSA P-256
  - [ ] Chống phát lại QR → TOTP + chặn trùng bước thời gian
  - [ ] Chống dùng nhiều lần → ràng buộc bảng LuotDi
  - [ ] Xác thực danh tính người xuất trình → nêu hiện trạng/giới hạn (liên quan mục 5)

## 3. Nhiều thiết bị cùng mất mạng [W][T]
Góp ý: chỉ phát hiện trùng sau đồng bộ, chưa chặn tức thời; Bảng 3.2 mới kiểm chứng bằng test tích hợp.
- [ ] Nêu rõ đây là giới hạn bản chất của mô hình ngoại tuyến + biện pháp giảm thiểu (cảnh báo gian lận, khóa vé)
- [ ] Thực nghiệm trên 2 điện thoại thật: cùng vé lượt, cả hai mất mạng → quét → đồng bộ
- [ ] Bổ sung ảnh/video, nhật ký vào Bảng 3.2

## 4. Cập nhật gói soát vé giữa phiên [C][W]
Hiện trạng (context 02/12): máy không được báo khi server đóng phiên/chuyến; server vẫn nhận lượt quét sau khi phiên kết thúc (chỉ kiểm tra hạn gói 24 giờ).
- [ ] Vé mua sau thời điểm tải gói
- [ ] Vé bị khóa / thu hồi
- [ ] Gói dữ liệu hết hạn
- [ ] Thiết bị bị mất
- [ ] Nhân viên đổi ca
- [ ] [C] Từ chối lượt quét có thời điểm sau khi phiên kết thúc
- [ ] [C] (Tùy chọn) tải gói bổ sung/danh sách thu hồi định kỳ khi có mạng

## 5. Xác thực định danh hành khách [C][W]
Góp ý: phương pháp chưa bảo đảm độ tin cậy.
- [ ] Mô tả rõ quy trình duyệt hồ sơ ưu tiên / CCCD (ai duyệt, căn cứ gì)
- [ ] Nêu cách nhân viên đối chiếu người xuất trình vé (ảnh đại diện trên màn soát…)
- [ ] Ghi rõ phần mô phỏng (VNeID, thẻ ngân hàng, ví điện tử) và hướng tích hợp thật

## 6. Đánh giá bảo mật toàn hệ thống [W]
- [ ] Quản lý, lưu trữ, xoay vòng, thu hồi khóa ECDSA
- [ ] Bảo vệ bí mật TOTP (HKDF-SHA256 – `MatMaService.PhaiSinhBiMatTotp`, AES-256-GCM)
- [ ] Quản lý khóa SQLCipher trên thiết bị
- [ ] Toàn vẹn gói dữ liệu ngoại tuyến
- [ ] Toàn vẹn nhật ký lượt quét khi thiết bị bị mất / bị xâm nhập

## 7. Bảo vệ dữ liệu cá nhân [C][W]
- [ ] Phân quyền truy cập ảnh CCCD, số điện thoại, hồ sơ ưu tiên
- [ ] Thời hạn lưu trữ và xóa dữ liệu
- [ ] Kiểm soát lạm dụng tra cứu khẩn cấp (ghi nhật ký, lý do tra cứu, giới hạn)

## 8. Nghiệp vụ chưa hoàn thiện [C][W]
Nếu không làm kịp thì ghi vào hạn chế / hướng phát triển.
- [ ] Tính giá theo chặng (24 tuyến tính phí đang áp giá cao nhất toàn tuyến)
- [ ] Thanh toán trực tuyến thật
- [ ] Hủy vé, hoàn tiền
- [ ] Đối soát giao dịch tài chính
- [ ] Quản lý trạm dừng và lộ trình chi tiết (156/158 tuyến chưa có trạm)

## 9. Chất lượng dữ liệu vận hành [W]
- [ ] Nguồn dữ liệu (Nghị quyết `09/2026/NQ-HĐND`, `xe_buyt_tphcm_2025.xlsx`…) và thời điểm cập nhật
- [ ] Độ chính xác biểu giá, lộ trình, trạm dừng
- [ ] Phân biệt dữ liệu thật và dữ liệu demo (xe `51C-xxx.xx`, chuyến chiều về, trạm `GBS01`…)

## 10. Thiết kế CSDL [W][C][T]
Ràng buộc hiện có (`01_khoi_tao_SmartBusDb.sql`): `UQ_LuotDi_nhatKy`, `UX_LuotDi_veLuot`, `UX_LuotDi_totp`.
- [ ] Sửa mô tả khóa ngoại bảng LuotDi (trang 41)
- [ ] Mô tả các ràng buộc chống ghi lượt đi trùng
- [ ] [C] Thêm ràng buộc DB cho thẻ miễn phí 1 lượt/chuyến (hiện chỉ kiểm tra trong code `ChinhSachTuyen.DaCoLuotTrongChuyenAsync`)
- [ ] Nhất quán đơn hàng – thanh toán – vé – nhật ký soát vé
- [ ] [T] Kiểm chứng giao dịch đồng thời
- [ ] [T] Kiểm chứng gửi lại cùng một lô dữ liệu ngoại tuyến (idempotency)

## 11. Kiểm thử [W][T]
Bảng 3.1 (trang 61): mới có 9 test bảo mật, 2 test ngoại tuyến, 15 test API.
- [ ] Bảng Test Case: mã TC, mô tả, dữ liệu vào, kết quả mong đợi, kết quả thực tế, Pass/Fail
- [ ] Chạy lại toàn bộ test, cập nhật số liệu
- [ ] (Cân nhắc) đưa `Server.Tests/` lên GitHub làm minh chứng (đang bị `.gitignore`)

## 12. Mục tiêu hiệu năng [W][T]
- [ ] Thống nhất 1 con số (trang 14 ghi < 300 ms, trang 18 ghi < 500 ms)
- [ ] Đo thật trên thiết bị: số mẫu, trung bình, p95

## 13. Hình thức Word [W]
- [ ] Chuẩn hóa thuật ngữ (dùng thống nhất 1 cách gọi: vé lượt, thẻ miễn phí, phiên soát vé…)
- [ ] Bổ sung danh mục từ viết tắt (TOTP, ECDSA, HKDF, AES-GCM, QR, API, ERD, CCCD…)
- [ ] Điều chỉnh bảng biểu

## 14. Sơ đồ [W]
Soát file Word nộp 22/11. Chữ thân bài 13pt. Cỡ chữ in ra ước tính từ chiều cao chữ trong ảnh.

| Sơ đồ | Hiển thị | Ảnh gốc | Độ phân giải | Chữ in ra |
| --- | --- | --- | --- | --- |
| 2.3–2.14 Activity, Sequence | 15 cm | ~900–1000 px | 145–175 dpi | ~5–6 pt |
| 2.15–2.18 Lưu đồ thuật toán | 13,5 cm | ~710–750 px | 133–142 dpi | ~6 pt |
| 2.22 ERD | 15 × 9 cm | 1371 px | 232 dpi | ~3–4 pt |
| 2.19, 2.20 Sequence | 13,5 cm | 3252–3702 px | 600+ dpi | ~4 pt |
| Hình 2.1–2.5 phác thảo UI | 6,8 cm | 313 px | 117 dpi | mờ |

- [ ] Tăng chữ trong draw.io lên 14–16 pt (in ra ~9–11 pt)
- [ ] Xuất lại PNG zoom 300% (≥ 300 dpi) hoặc chèn EMF/SVG
- [ ] ERD: tách theo nhóm (Người dùng & ưu tiên; Đơn hàng – Thanh toán – Vé; Tuyến – Chuyến – Xe; Soát vé – Lượt đi – Cảnh báo) hoặc đặt trang ngang; đường nối không cắt nhau
- [ ] Sequence 2.19, 2.20: vẽ lại cùng kiểu ký hiệu với 2.9–2.14, bỏ tiêu đề trong ảnh
- [ ] Thống nhất chiều rộng hình (15 cm hoặc 13,5 cm)
- [ ] Phác thảo UI 2.1–2.5: thay ảnh độ phân giải cao hơn
- [ ] Thống nhất đánh số "Sơ đồ 2.x" và "Hình 2.x" (đang trùng số), cập nhật danh mục
