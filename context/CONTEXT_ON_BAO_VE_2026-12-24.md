# SmartBus: context ôn bảo vệ (24/12/2026)

Code đang dùng: `D:\SB`. Các thư mục `Project` trong `D:\mon hoc\DoAnTN\Thinh` là bản cũ.
Báo cáo đã chốt, nếu lệch thì sửa code. Trả lời ngắn gọn, đi thẳng vào ý.

## 1. Cách tìm code (`Ctrl+Shift+F`)

| Gõ | Ra |
|---|---|
| `// Xử lý ` + tên | một chức năng |
| `// T3.` | cả luồng 3 |
| `T3.05` | đúng một bước |
| `// HT.` | hàm dùng chung |

Tên chức năng: Đăng ký, Đăng nhập (2 chỗ), Mã hóa CCCD, Xác thực định danh, Cấp thẻ miễn phí, Ký số vé, Sinh bí mật TOTP, Tạo mã QR, Thanh toán VNPAY, Hủy vé, Mở kho SQLCipher, Kiểm tra vé offline, Đồng bộ, Cảnh báo quét trùng, Kết thúc phiên soát vé, Duyệt hồ sơ ưu tiên, Hoàn tiền, Tính giá chặng, Quét QR dán xe, Tra cứu tuyến, Lịch sử lượt đi, Tra cứu khẩn cấp, Xác nhận thủ công, Khóa vé, Mở khóa vé, Nhật ký quét, Cảnh báo gian lận, Lưu tuyến xe, Lưu trạm dừng, Tạo lộ trình, Sửa lộ trình, Lưu xe buýt, Tạo chuyến xe, Lưu giá vé, Khóa tài khoản, Nhóm đối tượng, Thiết bị soát vé, Báo cáo tổng hợp, Thống kê doanh thu, Thống kê vé miễn phí, Xuất Excel.

`F4` nhảy tới kết quả kế tiếp. Kết quả xếp theo file, nên đọc theo số.

## 2. Các luồng (T1–T7 chính, T8–T17 mở rộng)

1. Tài khoản và định danh
2. Hồ sơ ưu tiên
3. Thẻ miễn phí
4. Mua vé và thanh toán
5. Hủy vé, hoàn tiền
6. Soát vé
7. Đồng bộ
8. Tính giá theo chặng, vùng
9. Quét QR dán trên xe
10. Tra cứu tuyến, lịch sử lượt đi
11. Tra cứu khẩn cấp, xác nhận thủ công
12. Khóa, mở khóa vé
13. Nhật ký quét, cảnh báo gian lận
14. Quản lý tuyến, trạm, lộ trình, xe, chuyến
15. Quản lý giá vé, tài khoản, nhóm đối tượng, thiết bị
16. Báo cáo, xuất CSV/Excel
17. Thống kê vé miễn phí / tốn tiền

Luồng trục khi demo: **1 → 3 → 6 → 7**, rồi mở Web Admin xem nhật ký.

## 3. Thuật toán

| Thuật toán | Cơ chế | Để làm gì |
|---|---|---|
| ECDSA P-256 | Khóa riêng ký SHA-256 của nội dung vé (JSON), ra 64 byte; khóa công khai kiểm | Chống vé giả, vé bị sửa |
| HKDF-SHA256 | Khóa gốc + muối ngẫu nhiên + mã vé ra bí mật 32 byte | Mỗi vé một bí mật |
| TOTP (HMAC-SHA256) | Xem mục 4 | Chống chụp màn hình |
| AES-256-GCM | Lưu `nonce (12) · tag (16) · bản mã` | Giấu dữ liệu cần đọc lại |
| HMAC-SHA256 (CCCD) | `HMAC(khóa, "smartbus:lookup:cccd:v1:" + CCCD)` | Tra cứu, chặn trùng |
| HMAC-SHA512 | Tham số `vnp_` sắp theo tên, ký bằng chuỗi bí mật | Yêu cầu của VNPAY |
| PBKDF2 | `PasswordHasher` của ASP.NET | Băm mật khẩu |
| SQLCipher | AES-256 theo trang (CBC + HMAC, không phải GCM) | Kho trên máy soát |
| JWT (HMAC-SHA256) | Ký mã người dùng và vai trò | Không sửa được vai trò |
| SHA-256 | Băm `goiId · giờ quét · kết quả · QR` | Nhận ra sự kiện gửi lặp |

Một cặp khóa ECDSA ký cho mọi vé. `Ve.khoaKySoId` trỏ tới `KhoaKySo`, cho biết vé ký bằng khóa nào để còn đổi khóa được.

## 4. TOTP từng bước (ví dụ với bí mật giả `01 02 … 20`)

1. `1798012810 ÷ 30 = 59933760` dư 10
2. Viết thành 8 byte: `00 00 00 00 03 92 84 40`
3. HMAC-SHA256(bí mật, 8 byte) ra 32 byte: `59 c3 ff 1f 88 c7 6a 66 … 94`
4. Byte cuối `94`, lấy 4 bit cuối được `4`: bắt đầu từ vị trí 4 (đếm từ 0)
5. `88 c7 6a 66` → `(136−128)×16777216 + 199×65536 + 106×256 + 102 = 147286630`
6. 8 chữ số cuối: **47286630**

Máy soát chấp nhận bước hiện tại và ±1.

## 5. Xác thực định danh

- `capNhatThongTin` → `GanCccd`: `cccdMaHoa` (AES), `cccdBam` (HMAC), `cccd` để `null`.
- `xacThucDinhDanh` ghi vào `NguoiDung`: `phuongThucXacThuc`, `ngayXacThuc`, `minhChungXacThuc`, `ngayCapNhat`. Không có cột "đã xác thực".
- Xong thì cấp thẻ miễn phí. Cấp lỗi thì định danh vẫn thành công.
- CCCD chỉ kiểm có số và có ảnh. VNeID, ngân hàng, ví điện tử là **mô phỏng**.
- Đã xác thực bằng CCCD mà đổi số CCCD thì phải xác thực lại.

## 6. QR thẻ miễn phí: DB → BE → FE

1. `Ve` lưu `maVe`, `chuKy`, `biMatTotpMaHoa` (ghi lúc `phatHanhVe`). Không lưu chuỗi QR.
2. `GET /api/Ve/the-mien-phi` giải mã bí mật, trả `biMatTotp` và `chuKyBase64`.
3. App lưu SecureStore, mỗi giây ghép `SMARTBUS:v1:{maVe}:{mã 8 số}:{chữ ký}` rồi vẽ.

QR **không được mã hóa**. Máy soát lấy nội dung đã ký và khóa công khai từ gói đã tải.

## 7. Câu dễ bị hỏi xoáy

- **Đổi QR 30 giây:** phải sửa đồng bộ `viVeOffline.ts`, `soatVeOffline.mjs`, `MatMaService.cs`, `SoatVeService.cs`, `VeService.cs` và đồng hồ đếm ngược trong `App.tsx`.
- **Đổi hạn vé:** chỉ áp dụng cho vé mới, vì hạn nằm trong nội dung đã ký.
- **AES, HKDF, CCCD dùng khóa gì:** code cho tách `Security:TotpMasterKey`. Lần kiểm tra gần nhất chỉ thấy `TotpEncryptionKey`, tức đang dùng chung. Hướng cải tiến là tách khóa.
- **Gửi bí mật TOTP xuống máy có an toàn không:** có rủi ro nếu máy bị root, đổi lại dùng được offline.

## 8. Việc còn treo

- **Hạn thẻ miễn phí:** script `08_chinh_sach_mien_phi_tuyen.sql` đặt 31/12/2026. Chưa kiểm tra CSDL. Demo sau ngày đó thì cần gia hạn.
- **Git:** 5 commit chưa push, cộng thay đổi chưa commit (gồm toàn bộ comment đánh dấu). `main` trên GitHub từng bị force push lùi về `fd60302` (thấy ngày 23/12), cần hỏi rõ trước khi push.
- **Test:** app 27/27 đạt. Server 197/197 đạt (chạy lại 24/12/2026).
- **Khóa ký ECDSA** từng lộ một phần trong chat: tạo cặp khóa mới sau bảo vệ.

## 9. Bảng mã đầy đủ

| Mã | File | Nội dung |
|---|---|---|
| `T1.01` | `DangKyScreen.tsx` | [App] Bấm đăng ký |
| `T1.02` | `XacThucController.cs` | [API] Nhận yêu cầu đăng ký |
| `T1.03` | `XacThucService.cs` | [Service] Tạo tài khoản, băm mật khẩu, lưu CCCD |
| `T1.04` | `App.tsx` | [App] Đăng nhập |
| `T1.05` | `XacThucController.cs` | [API] Đăng nhập |
| `T1.06` | `XacThucService.cs` | [Service] Kiểm tra mật khẩu, trả JWT |
| `T1.07` | `HoSoCaNhan.tsx` | [App] Lưu thông tin hành chính và CCCD |
| `T1.08` | `XacThucService.cs` | [Service] Cập nhật hồ sơ, mã hóa CCCD |
| `T1.09` | `HoSoCaNhan.tsx` | [App] Tải ảnh minh chứng |
| `T1.10` | `XacThucService.cs` | [Service] Lưu tệp minh chứng |
| `T1.11` | `HoSoCaNhan.tsx` | [App] Gửi yêu cầu xác thực |
| `T1.12` | `XacThucController.cs` | [API] Xác thực xong thì cấp thẻ |
| `T1.13` | `XacThucService.cs` | [Service] Ghi kết quả xác thực |
| `T2.01` | `HoSoHanhKhach.tsx` | [App] Chọn tệp minh chứng ưu tiên |
| `T2.02` | `HoSoHanhKhach.tsx` | [App] Nộp hồ sơ |
| `T2.03` | `XacThucController.cs` | [API] Nhận hồ sơ |
| `T2.04` | `XacThucService.cs` | [Service] Lưu hồ sơ chờ duyệt |
| `T2.05` | `main.tsx` | [Web Admin] Danh sách chờ duyệt |
| `T2.06` | `XacThucController.cs` | [API] Duyệt hoặc từ chối |
| `T2.07` | `XacThucService.cs` | [Service] Ghi kết quả duyệt |
| `T3.01` | `App.tsx` | [App] Mở ví thẻ miễn phí |
| `T3.02` | `VeController.cs` | [API] Lấy hoặc cấp thẻ |
| `T3.03` | `VeService.cs` | [Service] Kiểm đã xác thực, chống cấp trùng |
| `T3.04` | `VeService.cs` | Tạo đơn 0 đồng |
| `T3.05` | `VeService.cs` | Phát hành và ký vé (HT.01) |
| `T3.06` | `VeService.cs` | Trả thẻ về app (HT.06) |
| `T4.01` | `App.tsx` | [App] Chọn vé, tạo đơn |
| `T4.02` | `VeController.cs` | [API] Tạo đơn |
| `T4.03` | `VeService.cs` | [Service] Tính giá, lưu đơn |
| `T4.04` | `ThanhToanMoPhongModal.tsx` | [App] Thanh toán mô phỏng |
| `T4.05` | `VeController.cs` | [API] Thanh toán mô phỏng |
| `T4.06` | `VeService.cs` | [Service] Thành công thì phát hành vé |
| `T4.07` | `ThanhToanMoPhongModal.tsx` | [App] Mở VNPAY |
| `T4.08` | `ThanhToanController.cs` | [API] Tạo link VNPAY |
| `T4.09` | `VnPayService.cs` | [Service] Ký link HMAC-SHA512 |
| `T4.10` | `ThanhToanController.cs` | [API] VNPAY gọi về |
| `T4.11` | `VnPayService.cs` | [Service] Kiểm chữ ký, số tiền, phát hành vé |
| `T5.01` | `HuyVeModal.tsx` | [App] Gửi yêu cầu hủy |
| `T5.02` | `VeController.cs` | [API] Hủy vé |
| `T5.03` | `VeService.HuyVe.cs` | [Service] Kiểm điều kiện, khóa vé |
| `T5.04` | `main.tsx` | [Web Admin] Xử lý hoàn tiền |
| `T5.05` | `AdminController.HoanTien.cs` | [API] Xác nhận hoàn hoặc từ chối |
| `T6.01` | `SoatVeScreen.tsx` | [App] Mở phiên soát vé |
| `T6.02` | `VanHanhController.cs` | [API] Bắt đầu phiên |
| `T6.03` | `VanHanhService.cs` | [Service] Tạo phiên |
| `T6.04` | `SoatVeScreen.tsx` | [App] Tải gói kiểm tra |
| `T6.05` | `SoatVeController.cs` | [API] Đóng gói vé, khóa, bí mật |
| `T6.06` | `khoSoatVe.ts` | [App] Mở kho SQLCipher |
| `T6.07` | `khoSoatVe.ts` | [App] Lưu gói |
| `T6.08` | `SoatVeScreen.tsx` | [App] Đọc QR |
| `T6.09` | `khoSoatVe.ts` | [App] Kiểm và lưu lượt quét |
| `T6.10` | `soatVeOffline.mjs` | [App] 5 lớp kiểm tra |
| `T6.11` | `SoatVeScreen.tsx` | [App] Bấm Kết thúc phiên soát vé |
| `T6.12` | `VanHanhController.cs` | [API] Nhận yêu cầu kết thúc phiên |
| `T6.13` | `VanHanhService.cs` | [Service] Đóng phiên soát vé |
| `T7.01` | `SoatVeScreen.tsx` | [App] Tự đồng bộ |
| `T7.02` | `SoatVeScreen.tsx` | [App] Nút Đồng bộ |
| `T7.03` | `khoSoatVe.ts` | [App] Gửi sự kiện chưa đồng bộ |
| `T7.04` | `SoatVeController.cs` | [API] Nhận sự kiện |
| `T7.05` | `OfflineSyncService.cs` | [Service] Chống gửi lặp, ghi nhật ký, cảnh báo |
| `T7.06` | `OfflineQrValidationService.cs` | [Service] Máy chủ kiểm lại QR |
| `T8.01` | `ChiTietMuaVeModal.tsx` | [App] Tải danh sách trạm lên, trạm xuống của tuyến |
| `T8.02` | `VeController.cs` | [API] Trả các mốc chặng của tuyến |
| `T8.03` | `VeService.cs` | [Service] Lấy mốc chặng theo lộ trình |
| `T8.04` | `ChiTietMuaVeModal.tsx` | [App] Chọn trạm xong thì hỏi giá |
| `T8.05` | `VeController.cs` | [API] Nhận trạm lên, trạm xuống để tính giá |
| `T8.06` | `VeService.cs` | [Service] Tính giá chặng theo vùng |
| `T8.07` | `GiaVung.cs` | [Service] Đổi thứ tự trạm ra vùng |
| `T8.08` | `GiaVung.cs` | [Service] Tính bậc giá từ vùng lên, vùng xuống |
| `T8.09` | `GiaVung.cs` | [Service] Tính tiền miễn giảm của chặng |
| `T9.01` | `QuetQrXeScreen.tsx` | [App] Camera đọc QR dán trên xe |
| `T9.02` | `VanHanhController.cs` | [API] Nhận mã QR tĩnh của xe |
| `T9.03` | `VanHanhService.cs` | [Service] Tìm xe, chuyến đang chạy theo mã QR |
| `T9.04` | `App.tsx` | [App] Tuyến miễn phí: mở thẻ. Tuyến có phí: hiện giá vé |
| `T10.01` | `TuyenVaLichSu.tsx` | [App] Màn hình tra cứu tuyến |
| `T10.02` | `VanHanhController.cs` | [API] Trả danh sách tuyến |
| `T10.03` | `VanHanhService.cs` | [Service] Lấy danh sách tuyến theo bộ lọc |
| `T10.04` | `TuyenVaLichSu.tsx` | [App] Bấm vào một tuyến để xem chi tiết |
| `T10.05` | `VanHanhController.cs` | [API] Trả chi tiết tuyến |
| `T10.06` | `VanHanhService.cs` | [Service] Lấy chi tiết tuyến, lộ trình, trạm |
| `T10.07` | `TuyenVaLichSu.tsx` | [App] Màn hình lịch sử lượt đi |
| `T10.08` | `VeController.cs` | [API] Trả lịch sử lượt đi của người dùng |
| `T10.09` | `VeService.cs` | [Service] Lấy lịch sử lượt đi |
| `T11.01` | `SoatVeScreen.tsx` | [App] Nhân viên bấm tra cứu khẩn cấp |
| `T11.02` | `SoatVeController.cs` | [API] Nhận yêu cầu tra cứu khẩn cấp |
| `T11.03` | `SoatVeService.cs` | [Service] Tìm vé khi khách không mở được QR |
| `T11.04` | `SoatVeScreen.tsx` | [App] Bấm xác nhận thủ công |
| `T11.05` | `SoatVeController.cs` | [API] Nhận xác nhận thủ công |
| `T11.06` | `SoatVeService.cs` | [Service] Ghi lượt đi xác nhận thủ công |
| `T12.01` | `SoatVeScreen.tsx` | [App] Nhân viên khóa vé nghi ngờ |
| `T12.02` | `VeController.cs` | [API] Nhận yêu cầu khóa vé |
| `T12.03` | `VeService.cs` | [Service] Đổi trạng thái vé sang tạm khóa / thu hồi |
| `T12.04` | `main.tsx` | [Web Admin] Trang Vé: nút Tạm khóa, Mở khóa |
| `T12.05` | `AdminController.cs` | [API] Quản trị mở khóa vé |
| `T13.01` | `main.tsx` | [Web Admin] Trang Nhật ký quét |
| `T13.02` | `AdminController.cs` | [API] Trả nhật ký quét |
| `T13.03` | `main.tsx` | [Web Admin] Trang Cảnh báo gian lận |
| `T13.04` | `AdminController.cs` | [API] Trả danh sách cảnh báo |
| `T13.05` | `AdminController.cs` | [API] Quản trị kết luận cảnh báo |
| `T14.01` | `main.tsx` | [Web Admin] Trang Tuyến xe |
| `T14.02` | `VanHanhController.cs` | [API] Nhận thông tin tuyến cần lưu |
| `T14.03` | `VanHanhService.cs` | [Service] Lưu tuyến xe |
| `T14.04` | `main.tsx` | [Web Admin] Trang Trạm dừng |
| `T14.05` | `VanHanhController.cs` | [API] Nhận thông tin trạm cần lưu |
| `T14.06` | `VanHanhService.cs` | [Service] Lưu trạm dừng |
| `T14.07` | `main.tsx` | [Web Admin] Trang Lộ trình |
| `T14.08` | `main.tsx` | [Web Admin] Form tạo / sửa lộ trình |
| `T14.09` | `AdminController.cs` | [API] Tạo lộ trình |
| `T14.10` | `AdminController.cs` | [API] Sửa lộ trình |
| `T14.11` | `main.tsx` | [Web Admin] Trang Xe buýt |
| `T14.12` | `VanHanhController.cs` | [API] Nhận thông tin xe cần lưu |
| `T14.13` | `VanHanhService.cs` | [Service] Lưu xe buýt |
| `T14.14` | `main.tsx` | [Web Admin] Trang Chuyến xe |
| `T14.15` | `main.tsx` | [Web Admin] Form tạo chuyến xe |
| `T14.16` | `AdminController.cs` | [API] Tạo chuyến xe |
| `T14.17` | `AdminController.cs` | [API] Sửa chuyến xe |
| `T14.18` | `AdminController.cs` | [API] Đổi trạng thái chuyến (chạy, hoàn thành, hủy) |
| `T14.19` | `AdminController.cs` | [API] Khởi tạo chuyến cho ngày mới |
| `T15.01` | `main.tsx` | [Web Admin] Trang Giá vé |
| `T15.02` | `AdminController.cs` | [API] Lưu giá vé |
| `T15.03` | `main.tsx` | [Web Admin] Trang Tài khoản |
| `T15.04` | `NguoiDungController.cs` | [API] Nhận thông tin tài khoản cần lưu |
| `T15.05` | `NguoiDungService.cs` | [Service] Lưu tài khoản |
| `T15.06` | `NguoiDungController.cs` | [API] Nhận yêu cầu khóa / mở tài khoản |
| `T15.07` | `NguoiDungService.cs` | [Service] Khóa / mở tài khoản |
| `T15.08` | `main.tsx` | [Web Admin] Trang Nhóm đối tượng ưu tiên |
| `T15.09` | `AdminController.cs` | [API] Lưu nhóm đối tượng |
| `T15.10` | `main.tsx` | [Web Admin] Trang Thiết bị soát vé |
| `T15.11` | `AdminController.cs` | [API] Lưu thiết bị soát vé |
| `T16.01` | `main.tsx` | [Web Admin] Trang Tổng quan, biểu đồ |
| `T16.02` | `AdminController.cs` | [API] Trả số liệu tổng quan |
| `T16.03` | `AdminController.cs` | [API] Trả báo cáo tổng hợp theo ngày, tuyến |
| `T16.04` | `BaoCaoController.cs` | [API] Trả lượt đi theo tuyến |
| `T16.05` | `BaoCaoService.cs` | [Service] Thống kê lượt đi theo tuyến |
| `T16.06` | `BaoCaoController.cs` | [API] Trả thống kê theo nhóm đối tượng |
| `T16.07` | `BaoCaoService.cs` | [Service] Thống kê theo nhóm đối tượng |
| `T16.08` | `BaoCaoController.cs` | [API] Trả doanh thu |
| `T16.09` | `BaoCaoService.cs` | [Service] Thống kê doanh thu |
| `T16.10` | `main.tsx` | [Web Admin] Bấm nút xuất CSV / Excel |
| `T16.11` | `AdminController.cs` | [API] Xuất CSV |
| `T16.12` | `AdminController.cs` | [API] Xuất Excel |
| `T16.13` | `XlsxWriter.cs` | [Service] Tạo file .xlsx |
| `T17.01` | `main.tsx` | [Web Admin] Gọi thống kê theo khoảng ngày, tuyến đang lọc |
| `T17.02` | `BaoCaoController.cs` | [API] Trả số lượt đi, số vé miễn phí / tốn tiền |
| `T17.03` | `BaoCaoService.cs` | [Service] Đếm lượt đi và vé: miễn phí (khách trả 0đ) / tốn tiền |
| `T17.04` | `main.tsx` | [Web Admin] Khung hiện số miễn phí / tốn tiền kèm tỷ lệ |
| `HT.01` | `VeService.cs` | Phát hành và ký vé (luồng 3, 4) |
| `HT.02` | `MatMaService.cs` | Ký ECDSA (3, 4) |
| `HT.03` | `MatMaService.cs` | Sinh bí mật TOTP (3, 4) |
| `HT.04` | `MatMaService.cs` | Mã hóa AES-GCM (1, 3, 4, 5) |
| `HT.05` | `MatMaService.cs` | Giải mã AES-GCM (1, 3–7) |
| `HT.06` | `VeService.cs` | Trả ví vé (3, 4) |
| `HT.07` | `viVeOffline.ts` | Tạo chuỗi QR (3, 4) |
| `HT.08` | `MatMaService.cs` | Tính mã TOTP ở máy chủ (3, 4, 7) |
| `HT.09` | `XacThucService.cs` | Mã hóa và băm CCCD (1) |
| `HT.10` | `MatMaService.cs` | Băm HMAC tra cứu (1, 6) |
| `HT.11` | `MatMaService.cs` | Máy chủ kiểm chữ ký (7) |
