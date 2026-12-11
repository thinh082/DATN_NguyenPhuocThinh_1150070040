# Kế hoạch: chạy dự án, chụp ảnh, thực nghiệm, rồi sửa Word – 09/12/2026

Thứ tự: **Giai đoạn 0 → 1 → 2 → 3**. Chỉ sửa Word (giai đoạn 3) khi đã có đủ ảnh và số liệu, để sửa một lần.

---

## Giai đoạn 0 – Chuẩn bị (máy này)
- [ ] Sao lưu DB: `sqlcmd -S localhost -E -Q "BACKUP DATABASE SmartBusDb TO DISK=N'E:\Project\DATN_NguyenPhuocThinh_1150070040\db_backup\SmartBusDb_20261209.bak'"` (file `.bak` không đẩy lên git).
- [ ] Chạy `Server/Database/12_ma_hoa_cccd.sql` (DB local chưa có cột `cccdMaHoa`, `cccdBam`). Khi server khởi động sẽ tự mã hóa CCCD cũ rồi xóa bản rõ.
- [ ] Chạy lại kiểm thử, lưu bằng chứng mới vào `context/ket_qua_kiem_thu/` (dự kiến Server 177, Client 24, Admin 6 = 207):
  - `cd Server.Tests && dotnet test -c Release --logger "trx;LogFileName=Server_2026-12-09.trx" --results-directory ../context/ket_qua_kiem_thu`
  - `cd Client && node --test --test-reporter=tap tests/*.test.mjs > ../context/ket_qua_kiem_thu/Client_2026-12-09.tap`
  - `cd Admin && npm test`
- [ ] Code nhỏ phục vụ đo p95 (chưa có trong app): ghi thời gian xác thực mỗi lần quét (`performance.now()` trước/sau `xacThucNgoaiTuyen`) vào bảng sự kiện cục bộ hoặc log, và có cách xuất (ví dụ nút "Xuất số đo" hoặc in log Metro). Không đổi logic soát vé.
- [ ] Chạy hệ thống:
  - Backend: `dotnet run --project Server --launch-profile http -- --urls "http://0.0.0.0:5056"`
  - Admin: `cd Admin && npm run dev` → http://localhost:5173
  - App: `Client/.env.local` đặt `EXPO_PUBLIC_API_BASE_URL=http://<IP máy>:5056`; dev build trên Nubia A36: `cd Client && npx expo run:android --device` (Expo Go không có SQLCipher).
- Tài khoản demo (mật khẩu `123456`): quản trị `admin@smartbus.vn`, soát vé `soatve01@smartbus.vn`, hành khách `thinh@smartbus.vn`. QR xe demo `11111111-1111-1111-1111-111111111111`.

## Giai đoạn 1 – Chụp ảnh giao diện (lưu vào `word/screenshots/`)
Ảnh điện thoại chụp dọc, cùng độ phân giải; ảnh web chụp cửa sổ 1440 px, ẩn thanh dấu trang trình duyệt.

### App hành khách (`thinh@smartbus.vn`)
| File | Cách tạo màn hình | Thay / thêm trong Word |
|---|---|---|
| `App_05_MuaVeTinhPhi.png` (chụp lại) | Ví vé QR → Tuyến tính phí → danh sách có nút **"Chọn tuyến"** | Thay ảnh Hình 3.5 (ảnh cũ còn nút "Mua vé") |
| `App_10_ChiTietTuyen_ChonChang.png` | Bấm "Chọn tuyến" tuyến **62-8** → chọn chiều, điểm lên, điểm xuống → thấy vùng lên/xuống, giá chặng, thực thu | Thay dòng `[Chèn ảnh: chi tiết tuyến…]` |
| `App_11_ViVe_Chang_HuyVe.png` | Mua vé chặng (thanh toán mô phỏng) → Ví vé: dòng "Chặng: A → B" và nút **Hủy vé** | Hình mới |
| `App_12_HuyVe_Form.png` | Bấm Hủy vé (trong 15 phút) → sheet: số tiền thực trả, % hoàn, tiền hoàn, hạn hủy, form ngân hàng/STK/tên/SĐT | Thay dòng `[Chèn ảnh: hủy vé…]` |
| `App_13_YeuCauHoanTien.png` | Sau khi xác nhận → danh sách yêu cầu: **Chờ hoàn tiền**, STK `****1234` (chụp thêm sau khi admin xử lý: Đã hoàn tiền có mã GD) | Cùng chỗ trên |
| `App_14_ViVe_NgoaiTuyen.png` | Bật chế độ máy bay → mở ví vé: QR vẫn đổi mã 30 giây, có nhãn ngoại tuyến | Hình mới (ví vé ngoại tuyến) |

### App soát vé (`soatve01@smartbus.vn`)
| File | Cách tạo | Word |
|---|---|---|
| `Soat_04_CapNhatGoi.png` | Đang mở phiên, hành khách mua vé mới → quét báo KHONG_CO_DU_LIEU → bấm **"Cập nhật gói kiểm tra"** → quét lại HOP_LE (chụp màn sau khi cập nhật) | Hình mới (C1) |
| `Soat_05_TraCuuKhanCap.png` | Tra cứu khẩn cấp theo CCCD → kết quả họ tên, CCCD/SĐT **đã che**, danh sách vé | Hình mới |
| `Soat_06_XacNhanThuCong_KhoaVe.png` | Từ kết quả tra cứu: xác nhận thủ công hoặc tạm khóa vé | Hình mới (tùy chỗ) |

### Web Admin (`admin@smartbus.vn`)
| File | Màn hình | Word |
|---|---|---|
| `Admin_06_YeuCauHoanTien.png` | Trang **Yêu cầu hoàn tiền**: danh sách lọc trạng thái, STK che | Thay dòng `[Chèn ảnh: Web Admin – Yêu cầu hoàn tiền…]` |
| `Admin_07_HoanTien_ChiTiet.png` | Chi tiết 1 yêu cầu đang chờ: STK đầy đủ, nút Đã chuyển khoản / Từ chối | Cùng chỗ |
| `Admin_08_BieuGia_PhanTramHoan.png` | Biểu giá có cột/ô **% hoàn khi hủy** | Cùng chỗ |
| `Admin_09_NguoiDung_CheSo.png` | Danh sách người dùng: CCCD `079*****1234`, SĐT che, nút khóa/mở tài khoản | Hình mới (C5) |
| `Admin_10_ThietBiSoatVe.png` | Danh sách thiết bị, khóa thiết bị đang có phiên (phiên tự kết thúc) | Hình mới (C3) |
| `Admin_11_Ve_MoKhoa.png` | Trang Vé điện tử: vé tạm khóa, mở khóa kèm lý do | Hình mới |
| `Admin_12_ChuyenXe_LoTrinh.png` | Chuyến xe (nút khởi tạo chuyến ngày mới) hoặc Lộ trình có chiều Đi/Về, phiên bản | Hình mới (tùy chỗ) |
| `Admin_13_BaoCao.png` | Báo cáo lượt đi theo tuyến / nhóm đối tượng / doanh thu | Hình mới (tùy chỗ) |

## Giai đoạn 2 – Thực nghiệm trên thiết bị (ghi lại số liệu, ảnh)
- [ ] **T1 – Hai máy cùng quét một vé khi mất mạng (góp ý 3).** Cần 2 thiết bị có dev build (Nubia + máy thứ hai; nếu thiếu máy, dùng Android Emulator làm máy 2 và ghi rõ). Mỗi máy mở phiên trên **cùng chuyến**, tải gói, tắt mạng; hành khách mở QR một **vé lượt**; máy 1 quét, máy 2 quét (cả hai báo HOP_LE); bật mạng, đồng bộ lần lượt. Ghi: giờ quét từng máy, kết quả tại máy, kết quả sau đồng bộ (1 LuotDi hợp lệ, 1 bị từ chối QUET_TRUNG), mã cảnh báo trên Admin. Chụp: 2 màn hình máy + `Admin_05_CanhBao` mới.
- [ ] **T2 – Đo thời gian xác thực ngoại tuyến (góp ý 12).** Trên Nubia, chế độ máy bay, quét ≥ 100 lần (vé lượt/vé tháng/thẻ miễn phí, có cả ca bị từ chối). Xuất số đo → tính số mẫu, trung bình, trung vị, p95, lớn nhất. So với mục tiêu < 0,5 giây.
- [ ] **T3 – Chặn chụp màn hình trên bản phát hành.** Build release (`npx expo run:android --variant release` hoặc APK EAS), mở ví vé, thử chụp/ghi màn hình. Ghi kết quả (màn đen / bị chặn / chụp được).
- [ ] (Tùy) **T4 – Khóa thiết bị khi đang có lượt chưa đồng bộ:** quét offline → admin khóa thiết bị → bật mạng đồng bộ → máy chủ từ chối. Ghi kết quả.

## Giai đoạn 3 – Sửa Word (giao Codex bằng một prompt, sau khi có ảnh + số liệu)
Sao lưu docx/drawio trước khi sửa; không dùng chữ "đề xuất"; chỉ ghi đúng code.

### A. Sửa lỗi hiện có
1. Chuyển đoạn **"Các ràng buộc chống trùng lặp và bảo toàn tính nhất quán dữ liệu đồng thời…"** đang nằm giữa MỤC LỤC và DANH MỤC SƠ ĐỒ về mục 2.4 (sau 2.4.2 hoặc đầu 2.4.3).
2. Thay 3 dòng `[Chèn ảnh: …]` ở chương 3 bằng ảnh giai đoạn 1; thay ảnh Hình 3.5.
3. Thống nhất **chặn chụp màn hình** giữa Tóm tắt, Kết luận và Bảng 3.3 theo kết quả T3.
4. Tóm tắt đồ án: bỏ câu "Hệ thống đã hoàn thiện đầy đủ luồng nghiệp vụ"; viết đúng phạm vi (thanh toán mô phỏng, hoàn tiền thủ công…).
5. Bảng 3.1: số liệu mới (dự kiến 177/24/6 = 207), thêm dòng `C1ToC5UnitTests` (3 ca), tên file bằng chứng ngày 09/12.

### B. Bổ sung nội dung code đã có
6. **Bảng 2.16 NguoiDung (số mới):** thêm `cccdMaHoa varbinary(256)` (AES-256-GCM), `cccdBam binary(32)` (HMAC-SHA256, chỉ mục duy nhất lọc `UX_NguoiDung_cccdBam`); sửa mô tả cột `cccd` (bản rõ cũ, để NULL sau khi mã hóa). Sửa ERD 2.25 và Class 2.27 (trang draw.io `11a`, `10a`, xuất đè ảnh).
7. **Bảng 2.46 (an toàn khóa):** thêm dòng "Vé và bí mật TOTP trong ví hành khách": lưu Expo SecureStore (Keystore); rủi ro máy hành khách bị root → lấy được chữ ký + bí mật để tạo QR; giới hạn: chỉ ảnh hưởng vé của chính tài khoản đó, vẫn bị chặn quét trùng, vé có hạn, có thể khóa/thu hồi vé.
8. **Ví vé ngoại tuyến của hành khách:** thêm đoạn ở 2.3 hoặc 1.3 (app tự sinh TOTP từ bí mật đã lưu, không cần mạng), kèm ảnh `App_14`.
9. **Bảng 2.4 (UC soát vé):** thêm luồng thay thế "Cập nhật gói kiểm tra" khi gặp KHONG_CO_DU_LIEU / cần trạng thái mới. Sửa Sequence soát vé (`15_Seq_SoatVe_Offline`) thêm bước gọi lại `goi-kiem-tra`.
10. **Bảng 2.5 (UC đồng bộ) + Bảng 2.45:** thêm ngoại lệ máy chủ từ chối lượt quét có thời điểm sau khi phiên kết thúc (C2) và từ chối đồng bộ từ thiết bị đã khóa (C3); dòng "Nhân viên đổi ca" ghi rõ C2.
11. **Use Case mới "Tra cứu khẩn cấp, xác nhận thủ công và tạm khóa vé"** (nhân viên soát vé): bảng đặc tả (đặt sau Bảng 2.11) + chèn Activity `Hinh_2_07_Activity_TraCuuCCCD_KhoaVe.png` và Sequence `Hinh_2_16_Seq_TraCuuCCCD_KhoaVe.png` (đã vẽ sẵn) vào 2.2.4/2.2.5; cập nhật Use Case tổng quát nếu chưa có UC này.
12. **Bảng 2.6 (UC quản trị):** thêm luồng: mở khóa vé (bắt buộc lý do), khóa/mở tài khoản người dùng, quản lý và khóa thiết bị soát vé (tự kết thúc phiên), khởi tạo chuyến cho ngày mới, lộ trình hai chiều Đi/Về và tạo phiên bản lộ trình khi đã có chuyến, báo cáo lượt đi theo tuyến / nhóm đối tượng / doanh thu.
13. **Bảng 2.3 (UC mua vé):** luồng thanh toán mô phỏng 3 kết quả (Thành công / Thất bại – thử lại / Hủy đơn), đơn chờ thanh toán hết hạn sau 30 phút.
14. **Mục 2.3:** chèn sơ đồ Deployment `Hinh_2_09_Deployment_KienTruc.png` làm sơ đồ đầu tiên của mục, kèm đoạn mô tả kiến trúc 3 thành phần.
15. Mục 3.1/3.2: một câu về Swagger (tài liệu API khi phát triển) và thông báo dạng toast trên app; thêm các hình mới của giai đoạn 1 vào 3.2.

### C. Kết quả thực nghiệm
16. **Bảng 3.3 (Nubia):** cập nhật dòng "Hai máy cùng quét…" theo T1; thêm dòng đo thời gian (số mẫu, trung bình, p95, max) theo T2; dòng chụp màn hình theo T3; (tùy) T4. Đoạn nhận xét sau bảng bỏ các câu "chưa đo p95", "chưa thử hai máy thật" nếu đã làm.
17. Kết luận – hạn chế: thêm **chưa có đối soát giao dịch tài chính với cổng thanh toán**; giữ các ý khác.

### D. Đánh số và kiểm tra
- Thêm 1 bảng đặc tả UC → các bảng sau Bảng 2.11 tăng 1 (2.12→2.13 …). Thêm Activity, Sequence tra cứu và Deployment → sơ đồ phía sau tăng tương ứng. Thêm Hình 3.x mới → các Hình 3 sau tăng.
- Sửa mọi câu dẫn số ("từ Bảng 2.12 đến Bảng 2.44", "Bảng 2.45", "Sơ đồ 2.27/2.28"…), cập nhật Mục lục và các danh mục bằng Word COM. Không xuất PDF.
- Cập nhật `context/GOP_Y_HOI_DONG_2026-12-07.md` (đánh dấu các ý đã xong) và ghi trước/sau vào `context/THAY_DOI_WORD_2026-12-09.md`.
