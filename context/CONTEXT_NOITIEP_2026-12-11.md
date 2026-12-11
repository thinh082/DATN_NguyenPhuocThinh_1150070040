# Context nối tiếp – SmartBus DATN (11/12/2026)

Repo `E:\Project\DATN_NguyenPhuocThinh_1150070040`, nhánh `main`. Người dùng nói tiếng Việt, muốn làm có kiểm soát: báo trước khi sửa lớn, không commit/push khi chưa được yêu cầu, Word chỉ ghi đúng những gì code đã làm (không bịa kết quả thực nghiệm).

## 1. Trạng thái git
- Commit cuối trên `origin/main`: `f5a71fe`. **TẤT CẢ thay đổi từ 09/12 đến nay CHƯA COMMIT**, gồm:
  - Code VNPAY sandbox: `Server/Controllers/ThanhToanController.cs`, `Server/Services/VnPayService.cs`, `Server/Entities/CauHinhCongThanhToan.cs`, `Server/Database/13_cau_hinh_vnpay.sql`, `Server.Tests/VnPayTests.cs`, sửa `Program.cs`, `SmartBusDbContext.cs`, `DuLieuKhoiTao.cs`, `Client/ThanhToanMoPhongModal.tsx`, `Client/services/veService.ts`.
  - Đo thời gian xác thực: `Client/services/thongKeThoiGian.mjs(.d.mts)`, `Client/tests/thongKeThoiGian.test.mjs`, `Client/services/khoSoatVe.ts`, `Client/SoatVeScreen.tsx`.
  - draw.io `word/SmartBus - So do UML va ERD.drawio` (46 trang), PNG `word/diagrams/`, ảnh `word/screenshots/` (+ ảnh ghép `Word_*.png`), tools `word/tools/ve_lai_erd_class_2026-12-09.py`, `ve_vnpay_2026-12-09.py`, `export_drawio.py`, `schema_2026-12-09/`.
  - Word/PDF báo cáo, báo cáo giải trình, các script trong `context/` (`sua_word_*`, `chen_anh_*`, `viet_lai_dac_ta_uc_*`, …) và ghi chú `context/THAY_DOI_WORD_2026-12-09_IN.md` (mục A–N: toàn bộ thay đổi Word).
  - Bản `.backup_*.docx` trong `word/NopBai_DATN_1150070040/` (nhiều bản, nên cân nhắc không commit hết).
- Việc còn treo: **commit + push** trước khi nộp link GitHub (người dùng chưa yêu cầu).

## 2. Kiểm thử
Server 191/191 (`dotnet test Server.Tests -c Release` khi server đang chạy bản Debug), Client 27/27 (`cd Client && node --test tests/*.test.mjs`, `npx tsc --noEmit`), Admin 6/6 (`npm test`, `npm run build`) = 224/224. Bằng chứng: `context/ket_qua_kiem_thu/Server_2026-12-09.trx`, `Client_2026-12-09.tap`.

## 3. VNPAY sandbox – đã test thật 09/12
Merchant `QLWU8WAP`, secret trong user-secrets + DB (AES-256-GCM). ngrok `https://celtic-rebuff-trekker.ngrok-free.dev` → `localhost:5056`. Đơn 20347: IPN mã 00 → DaThanhToan, phát hành vé; đơn 20348: mã 24 → ThanhToan ThatBai, đơn giữ ChoThanhToan; gửi lại IPN → RspCode 02. App mở VNPAY bằng `Linking.openURL` (trình duyệt ngoài, người dùng chấp nhận). Lỗi cũ chưa sửa: thanh toán mô phỏng "Thất bại" gán `DonHang.trangThai='ThatBai'` vi phạm `CK_DonHang_trangThai`.

## 4. Báo cáo Word (bản cuối, sẵn sàng in)
File `word/NopBai_DATN_1150070040/NguyenPhuocThinh_1150070040_BaoCaoDATN.docx` + `.pdf` (112 trang: 20 trang đầu không số, nội dung 1–92). Đã rà PDF: không nhảy trang, mục lục/danh mục 159 dòng đúng số trang. Tóm tắt hiện trạng:
- Bìa tháng 12/2026; viền trang chỉ trang 1 (người dùng tự chỉnh). Lịch làm việc có ngày 24/08–30/08 … 30/11–06/12.
- 10 bảng đặc tả UC (khung 13 dòng theo `context/MAU_STYLE_WORD_DATN_CHUYEN_NGANH.md`), Bảng 2.4 UC thanh toán VNPAY; Bảng 2.11–2.44 cấu trúc 34 bảng CSDL (đối chiếu khớp DB thật); Bảng 2.45–2.48 mục 2.6; Bảng 3.1 (unit test + tổng 224/224), 3.2 (13 TC, TC-11 = thanh toán), 3.3 (Nubia).
- 33 sơ đồ: Use Case có UC VNPAY + tác nhân Cổng VNPAY; Activity/Sequence VNPAY (2.6, 2.14); ERD 2.26–2.29, Class 2.30–2.33 (4 nhóm, đủ 34 bảng, Class bội số 1 / 1..*); đã xóa lưu đồ giá vùng. 40 hình (chương 3 có 35, ảnh điện thoại ghép 2 ảnh/hàng), mọi hình viền đen 0,5 pt.
- Tài liệu tham khảo 12 mục IEEE; Danh mục từ viết tắt 47 mục; văn phong nghiệp vụ, không coding hóa (3.2, đoạn dẫn, UC).
- Còn "chưa làm" ghi ở Hạn chế: chưa đo p95 thật, chưa thử 2 điện thoại thật, chưa đối soát tài chính, chưa nhật ký tra cứu khẩn cấp, chưa thời hạn lưu trữ dữ liệu, VNeID mô phỏng.
- Cập nhật mục lục: Word COM (`TablesOfContents.Update()` + `ExportAsFixedFormat`), chạy trên bản sao trong %TEMP% rồi copy về; luôn backup trước khi ghi đè. Kiểm tra Word không mở file trước khi ghi (`Get-Process WINWORD`).

## 5. Báo cáo giải trình
`word/NopBai_DATN_1150070040/NguyenPhuocThinh_1150070040_BaoCaoGiaiTrinh.docx` (2 trang, từ mẫu `C:\Users\nguye\Downloads\Mau baocaogiai_trinh_DATN (1).docx`): 14 góp ý (10 Đã sửa, 4 Sửa một phần: 5, 7, 8, 10), mục II 3 ý. Script `%TEMP%\dien_giaitrinh.py` (đã mất khi đóng phiên – nội dung có trong file docx).

## 6. Việc có thể làm tiếp
- Commit/push (khi người dùng yêu cầu).
- Slide bảo vệ (`word/SmartBus - Slide Bao Ve DATN (Chuan).pptx`) chưa cập nhật theo báo cáo mới (VNPAY, 224/224, ERD mới…).
- Video demo, README, đo p95 thật (nút "Xuất số đo (CSV)" trên app soát vé), sửa lỗi thanh toán mô phỏng thất bại.
- Sơ đồ tra cứu khẩn cấp (draw.io trang 07, 17) ghi sai "tạo cảnh báo" so với code (không có trong Word).
