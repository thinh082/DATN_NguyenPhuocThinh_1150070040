# Sửa Word trước khi in – 09/12/2026 (tối)

File: `word/NopBai_DATN_1150070040/NguyenPhuocThinh_1150070040_BaoCaoDATN.docx`
Backup trước khi sửa: `...BaoCaoDATN.backup_truoc_sua_in_2026-12-09.docx`
Script đã chạy: `context/sua_word_2026-12-09.py` (python-docx; chạy trên backup → file mới), sau đó Word (COM) cập nhật 4 mục lục/danh mục và số trang. 122 trang.
Đã chèn ảnh bằng `context/chen_anh_word_2026-12-09.py` (chạy trên file đã sửa chữ), 132 trang. PDF mới: `...BaoCaoDATN.pdf` (PDF cũ đổi tên `...backup_08-12.pdf`).

## Số liệu kiểm chứng lại hôm nay
- `dotnet test Server.Tests -c Release`: 191/191 (bằng chứng ghi đè `context/ket_qua_kiem_thu/Server_2026-12-09.trx`).
  Phân nhóm: MatMaUnit 37, OfflineQrUnit 25, GiaVung 29 + HuyVe 17 + CheSo 6 = 52, C1ToC5Unit 3, VnPayChuKyUnit 8, tích hợp 66 (gồm VnPayIntegration 6).
- Client `node --test tests/*.test.mjs` 27/27, `tsc --noEmit` không lỗi. Admin `npm test` 6/6, `npm run build` OK. Tổng 224/224.

## A. Trình bày
- Bìa (2 trang): tháng 11 → tháng 12 năm 2026. Lớp/ngành giữ nguyên.
- Chuyển đoạn "Các ràng buộc chống trùng lặp…" từ MỤC LỤC về cuối 2.4.3 (trước 2.5).
- Yêu cầu phi chức năng "Bảo mật vé điện tử": xóa 2 cụm tab, đồng bộ thụt lề.
- Sửa "cục bộvà", "Thứ ba, Dự án", khoảng trắng đôi ("định danh  làm", "HKDF-SHA256  [4]", "Xanh dương  –", "IPN;  Kết nối").
- Bảng 2.49 (cũ 2.48): điền ô nguồn trống, bỏ ô lặp "Dữ liệu  Minh họa", ghi chú thanh toán VNPAY sandbox.
- Chú thích bảng luôn đi cùng bảng, dòng tiêu đề bảng đi cùng dòng kế; xóa ngắt trang thừa giữa chú thích Bảng 2.47 và bảng.
- Cập nhật mục lục, danh mục sơ đồ/hình/bảng (Bảng 3.2 test case, Bảng 3.3 Nubia đã đúng).

## B. VNPAY sandbox và mâu thuẫn
- Tóm tắt (Mục tiêu, Kết quả: 224/224), Mở đầu, 1.1 (Đóng góp/giới hạn), 2.1, 2.5, 3.2, Kết luận, Hướng phát triển, Hạn chế: "thanh toán mô phỏng" → VNPAY sandbox (+ mô phỏng); "chống chụp màn hình" → "bật cờ chặn chụp màn hình"; Kết luận ghi rõ chặn chụp trên bản phát hành và quét trùng 2 máy thật chưa kiểm chứng.
- Bảng 2.3 (UC mua vé): mô tả, bước 4 (VNPAY + IPN HMAC-SHA512 + hỏi trạng thái 3 s), AF1, EF1 (IPN ≠ 00 → ThanhToan ThatBai, đơn giữ ChoThanhToan), thêm EF4 (IPN sai chữ ký/số tiền/không tìm thấy/đã xử lý → 97/04/01/02).
- Bảng 2.15 NguoiDung: thêm `cccdMaHoa`, `cccdBam`; sửa ghi chú `cccd`.
- Thêm Bảng 2.36 CauHinhCongThanhToan; đánh số lại Bảng 2.36–2.48 → 2.37–2.49 (cả tham chiếu trong văn bản).
- Bảng 2.47 (cũ 2.46): thêm dòng vnp_HashSecret và bí mật TOTP trong ví hành khách (SecureStore).
- Bảng 3.1: thêm C1ToC5UnitTests 3/3, VnPayChuKyUnitTests 8/8; tích hợp 66/66; Client 27/27; tổng 224/224, bằng chứng ngày 09/12.
- Bảng 3.2: thêm TC-17 (VNPAY sandbox: mã 00, mã 24, gửi lại IPN → 02); đoạn dẫn 17 trường hợp, 224 ca.
- Hạn chế: thêm "chưa đối soát giao dịch tài chính", "tra cứu khẩn cấp chưa ghi nhật ký riêng".
- Từ viết tắt: thêm IPN.

## C. Chức năng
- 2.1 (Quản trị viên): lộ trình 2 chiều theo phiên bản, thiết bị soát vé, khởi tạo chuyến ngày mới, khóa/mở khóa tài khoản, tạm khóa/mở khóa vé kèm lý do.
- 3.2: thêm đoạn VNPAY (API tao-url / vnpay-ipn / vnpay-return / trang-thai) và đoạn quản trị vận hành (phiên bản lộ trình, Khởi tạo ngày mới, thiết bị, tài khoản, mở khóa vé → NhatKyThuHoiVe). Đoạn Mobile thêm cập nhật gói, tra cứu khẩn cấp, tạm khóa vé.

## D. Ảnh chương 3 (17 → 35 hình)
- Thay ảnh Hình 3.5 bằng App_05 chụp lại.
- Thay 3 dòng `[Chèn ảnh: …]`: Hình 3.6 chọn chặng; 3.11 hủy vé (ghép 3 ảnh); 3.12 ví vé ngoại tuyến; 3.13–3.15 VNPAY (app, trang VNPAY, trang Return); 3.22–3.31 Web Admin (hoàn tiền, biểu giá, tài khoản, thiết bị, mở khóa vé, khởi tạo ngày mới, lộ trình 2 chiều, chi tiết lộ trình, đơn hàng VNPAY).
- Thêm 3.34–3.35 soát vé (cập nhật gói + tra cứu khẩn cấp; xác nhận thủ công + tạm khóa vé).
- Ảnh ghép lưu ở `word/screenshots/Word_*.png`. Không dùng Admin_12_ChuyenXe_LoTrinh, Admin_13_BaoCao, Admin_16_ThietBi_Form.
- 3.1: "158 chuyến đang chạy" → "316 chuyến đang chạy (mỗi tuyến một chuyến cho mỗi chiều)" (sau Khởi tạo ngày mới).

## Chưa làm
- Sơ đồ 2.5 / 2.12 (mua vé) vẫn vẽ thanh toán mô phỏng, chưa có VNPAY.
- Chưa có UC riêng cho tra cứu khẩn cấp; Deployment chưa chèn vào 2.3.

## E. Sơ đồ UML/ERD (09/12, khuya) – 139 trang
Backup: `word/SmartBus - So do UML va ERD.backup_truoc_ve_lai_erd_class_2026-12-09.drawio`, `...BaoCaoDATN.backup_truoc_sua_so_do_2026-12-09.docx`.
- Lỗi cũ: YeuCauHuyVe (ERD/Class A), MocLoTrinh/MucGiaChang (ERD B), LoTrinh/MocLoTrinh/MucGiaChang/VeService (Class B) vẽ bằng hình chữ nhật thường, không phải bảng/lớp; Ve nối thẳng DonHang (thực tế qua ChiTietDonHang); ERD chỉ có 19/34 bảng.
- Sinh lại từ schema CSDL thật (`word/tools/ve_lai_erd_class_2026-12-09.py`, dữ liệu `word/tools/schema_2026-12-09/`): 4 trang ERD + 4 trang Class, đủ 34 bảng, 50 khóa ngoại, ký hiệu chân chim theo NULL/UNIQUE, Class dùng tên/kiểu C# (camelCase) và phương thức service/API thật. Nhóm "đơn hàng, thanh toán, vé" và "soát vé, đồng bộ" bố trí 3 cột cho sơ đồ dọc, ảnh chèn thẳng (không xoay).
- `word/tools/ve_vnpay_2026-12-09.py`: Use Case tổng quát (Đặt vé & Thanh toán, UC Thanh toán qua VNPAY «extend», tác nhân Cổng thanh toán VNPAY); Activity mua vé (2.5) và Sequence mua vé (2.13) thêm VNPAY; trang mới 36 Activity và 37 Sequence thanh toán VNPAY.
- Word (`context/sua_so_do_word_2026-12-09.py`): thay Sơ đồ 2.2, 2.5, 2.13; thêm 2.6, 2.14, 2.29, 2.30, 2.33, 2.34; đánh số lại 34 sơ đồ; viết lại đoạn dẫn 2.4.1/2.4.2; thêm Bảng 2.4 UC thanh toán VNPAY (đánh số lại Bảng 2.4–2.49 → 2.5–2.50); DonHang.tongThanhToan decimal(19,2); chú thích sơ đồ thống nhất (nhãn đậm).
- Đối chiếu tự động 34 bảng cấu trúc trong Word với CSDL: khớp cột, kiểu, ràng buộc trạng thái.

## F. Mục 3.2 và màu bảng (09/12, khuya) – 138 trang
- Viết lại 5 đoạn mô tả ở 3.2 bằng lời thường (bỏ đường dẫn API, tên bảng/trạng thái trong code, tên thư viện) – script `context/sua_muc_3_2_bo_mau_bang_2026-12-09.py`.
- Bảng 3.1 và 3.2: bỏ nền xanh/xám và chữ màu (xanh, xanh lá), đưa về chữ đen nền trắng.

## G. Thu nhỏ hình (09/12, khuya) – 130 trang
- Lưu đồ (Sơ đồ 2.21–2.26), phác thảo giao diện (Hình 2.1–2.5) và ảnh chụp chương 3 (Hình 3.1–3.35): giới hạn chiều cao ảnh 10 cm, giữ tỷ lệ → 41 hình thu nhỏ, đa số trang có 2 hình. Script `context/thu_nho_hinh_2026-12-09.py` (tham số chiều cao tối đa). Backup `...backup_truoc_thu_nho_hinh_2026-12-09.docx`.

## H. Tài liệu tham khảo 25 → 12 (09/12, khuya) – 127 trang
- Giữ: NQ 09/2026 [1], Viblo ECDSA [2], RFC 6238 [3], Expo SDK [4], NQ 29/2024 [5], vietnammoi danh sách tuyến [6], ASP.NET Core [7], SQL Server [8], Giáo trình PTTK HTTT [9], Luật BVDLCN [10], NĐ 356/2025 [11], TT 36/2024 [12]; đánh số theo thứ tự xuất hiện.
- Gộp trích dẫn: FIPS 186-5 → [2]; HOTP RFC 4226 → [3]; Expo SQLite/SQLCipher, SecureStore → [4].
- Bỏ (và bỏ số trích dẫn trong câu): FIPS 186-5, RFC 5869 HKDF, US DOT, Hà Nội vé điện tử, Masabi ×2, ERA TAP TSI, NIST SP 800-57, TTQLGTCC tuyến 62-8 và tuyến 75.
- Script `context/rut_tai_lieu_tham_khao_2026-12-09.py`; backup `...backup_truoc_rut_tltk_2026-12-09.docx`.

## I. Bảng 3.1, 3.2 (10/12, 0h) – 125 trang
- Xóa đoạn "Các ràng buộc chống trùng lặp…" (cuối 2.4.3).
- Bảng 3.1: bỏ 3 dòng Kiểm thử tích hợp Backend, Ứng dụng di động (Client), Web quản trị (Admin); giữ các dòng unit test và dòng Tổng hợp (224/224).
- Bảng 3.2 (sau khi người dùng tự xóa TC-13/14/15): gộp TC-11 (chống gửi lặp) + TC-17 (VNPAY) thành TC-11 "Thanh toán đơn hàng"; đánh số lại TC-01…TC-13; định dạng giống Bảng 3.1 (chữ 11pt, tiêu đề đậm căn trái, cột mã TC đậm, bố cục cột cố định); đoạn dẫn ghi 13 trường hợp; 3.2 tham chiếu TC-11.
- Script `context/sua_bang_3_1_3_2_2026-12-10.py`; backup `...backup_truoc_sua_bang3_2026-12-10.docx`.

## J. Rút gọn đoạn dẫn (10/12) – 123 trang
- Viết ngắn, không thuật ngữ code: 5 đoạn trước lưu đồ (Sơ đồ 2.21–2.24, 2.26), đoạn dẫn 2.4.1 (ERD) và 2.4.2 (Class), 5 đoạn mục 3.2 (kèm số hình tham chiếu). Script `context/rut_gon_doan_dan_2026-12-10.py`; backup `...backup_truoc_rut_gon_doan_dan_2026-12-10.docx`.

## K. Ghép 2 ảnh điện thoại một hàng (10/12) – 121 trang
- Hình 3.1+3.2, 3.3+3.4, 3.5+3.6, 3.7+3.8, 3.9+3.10, 3.32+3.33 đặt cạnh nhau trong bảng 2 cột không viền; mỗi ảnh giữ chú thích và số riêng (danh mục hình vẫn đủ 35 mục). Script `context/ghep_2_anh_mot_hang_2026-12-10.py`; backup `...backup_truoc_ghep_hang_anh_2026-12-10.docx`.

## L. Đặc tả use case 12 → 10 bảng, Class bội số (10/12) – 114 trang
- Giữ khung 13 dòng theo MAU_STYLE (mục 4.1); viết lại ngắn gọn, không API/tên trường: UC01–UC10. Gộp "xác thực định danh + sử dụng thẻ miễn phí" thành UC08 (Bảng 2.8), gộp "hủy vé + xử lý hoàn tiền" thành UC10 (Bảng 2.10). Đánh số lại Bảng 2.11–2.48 (cấu trúc CSDL và các bảng mục 2.6). Phần đặc tả từ ~17 trang còn ~10 trang.
- Class Diagram: bội số đổi về `1` và `1..*` theo MAU_STYLE (mục 5); xuất lại 4 ảnh Sơ đồ 2.31–2.34.
- Script `context/viet_lai_dac_ta_uc_2026-12-10.py`; backup `...backup_truoc_viet_lai_uc_2026-12-10.docx`.

## M. Xóa lưu đồ giá vùng, viền ảnh (10/12) – 113 trang
- Xóa đoạn dẫn + ảnh + chú thích "Sơ đồ 2.26. Lưu đồ thuật toán tính giá vé lượt theo vùng"; đánh số lại Sơ đồ 2.27–2.34 → 2.26–2.33 (cả tham chiếu ở 2.4.1, 2.4.2). Còn 33 sơ đồ.
- Thêm viền đen mảnh 0,5 pt cho 73 ảnh (trừ 2 logo trang bìa).
- Script `context/xoa_luu_do_gia_vung_vien_anh_2026-12-10.py`; backup `...backup_truoc_xoa_luu_do_vien_anh_2026-12-10.docx`.

## N. Từ viết tắt + rà soát thứ tự (10/12)
- Danh mục từ viết tắt 20 → 47 mục (thêm ACID, AF, BR, CSV, EF, FIPS, FK, KPI, NĐ-CP, NFR, NIST, OTP, PDF, PEM, PK, POS, RSA, SDK, SQL, TC, TP.HCM, TT-BGTVT, UC, UQ, URL, UTC, VNPAY), sắp xếp lại theo bảng chữ cái tiếng Việt.
- Rà soát tự động: 26 tiêu đề mục không nhảy số; Sơ đồ 33, Hình 40, Bảng 54 đánh số liên tục, đúng style; trích dẫn [1]–[12] đúng thứ tự xuất hiện; không có tham chiếu Sơ đồ/Hình/Bảng trỏ tới số không tồn tại; mục lục khớp.
- Script `context/bo_sung_viet_tat_ra_soat_2026-12-10.py`.
- (10/12) Hướng phát triển: thêm ý mở rộng nếu TP.HCM duy trì chính sách miễn phí đến năm 2027.
- (10/12) Lịch làm việc: thêm ngày cho 15 tuần, từ 24/08–30/08 đến 30/11–06/12/2026; nới cột Tuần.
