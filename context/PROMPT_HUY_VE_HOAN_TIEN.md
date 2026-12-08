# Giao việc: Hủy vé và yêu cầu hoàn tiền

Repo: `E:\Project\DATN_NguyenPhuocThinh_1150070040`, nhánh `main`. Làm SAU KHI xong `context/PROMPT_GIA_VE_THEO_VUNG.md` (cùng sửa `VeService.cs`, `App.tsx`). Người dùng đã chốt thiết kế. Không commit, không push.

## Chính sách (riêng của phần mềm, không áp Thông tư 36/2024 vì đó là xe khách tuyến cố định)
- Hủy được khi: vé `HoatDong`, còn hạn, **chưa có lượt đi hợp lệ nào** (`LuotDi.trangThai = 'HopLe'`), và **trong vòng 15 phút kể từ `Ve.ngayPhatHanh`**, và biểu giá có `phanTramHoan` khác NULL.
- Số tiền hoàn = `phanTramHoan / 100 × số tiền hành khách thực trả cho vé đó` = `ChiTietDonHang.donGiaGoc − ChiTietDonHang.mienGiamMoiVe` (đã tính chặng/vùng và miễn giảm). Làm tròn đồng. Vé thực trả 0đ thì không hủy.
- Quá 15 phút hoặc đã quét: không hoàn, không cho hủy.
- Thời hạn 15 phút để thành hằng số dùng chung (một chỗ trong code), không thêm cấu hình mới.

## CSDL – script mới `Server/Database/11_huy_ve_hoan_tien.sql` (idempotent)
- `GiaVe` thêm `phanTramHoan decimal(5,2) NULL`, CHECK `phanTramHoan IS NULL OR phanTramHoan BETWEEN 0 AND 100`. NULL = loại vé không cho hủy.
  Dữ liệu mặc định: `VeLuot` và `VeThang` có giá thực thu > 0 → 90; `TheMienPhi` và biểu giá 0đ → NULL.
- Bảng `YeuCauHuyVe`:
  - `id`, `veId` FK Ve **UNIQUE** (mỗi vé 1 yêu cầu), `nguoiDungId` FK, `donHangId` FK
  - `lyDo nvarchar(500) NULL`
  - `soTienVe decimal(18,2)`, `phanTramHoan decimal(5,2)`, `soTienHoan decimal(18,2)` (lưu cố định tại thời điểm hủy)
  - `nganHang nvarchar(100)`, `tenChuTaiKhoan nvarchar(150)`, `sdtLienHe varchar(15)`
  - `soTaiKhoanMaHoa varbinary(512)` (AES-256-GCM qua `IMatMaService.MaHoaAes`), `soTaiKhoanCuoi char(4)` (4 số cuối để hiển thị `****1234`). KHÔNG lưu STK dạng rõ.
  - `trangThai varchar(20)` CHECK IN (`ChoHoanTien`, `DaHoanTien`, `TuChoi`), mặc định `ChoHoanTien`
  - `taoLuc`, `xuLyLuc NULL`, `nguoiXuLyId NULL` FK NguoiDung, `maGiaoDichHoan varchar(100) NULL`, `ghiChuXuLy nvarchar(500) NULL`
  - CHECK: `soTienHoan >= 0 AND soTienHoan <= soTienVe`; `trangThai = 'ChoHoanTien' OR xuLyLuc IS NOT NULL`; `trangThai <> 'DaHoanTien' OR maGiaoDichHoan IS NOT NULL`.
- Chạy trên DB local: `sqlcmd -S localhost -d SmartBusDb -E -b -f 65001 -i <file>` (chạy 2 lần).

## Server
- Entity + DbContext cho `YeuCauHuyVe`, thuộc tính `phanTramHoan` cho `GiaVe`.
- Hành khách (`[Authorize(Roles = "HanhKhach")]`, lấy userId từ claim `id`, chỉ vé của chính mình):
  - `GET /api/Ve/dieu-kien-huy?maVe=` → có hủy được không, lý do nếu không, số tiền thực trả, % hoàn, số tiền hoàn, thời điểm hết hạn hủy.
  - `POST /api/Ve/huy-ve` { maVe, nganHang, soTaiKhoan, tenChuTaiKhoan, sdtLienHe, lyDo } → kiểm tra lại điều kiện phía máy chủ trong transaction serializable; validate STK (chỉ số, 6–20 ký tự), tên, SĐT; thu hồi vé bằng cơ chế sẵn có (`Ve.trangThai = 'ThuHoi'` + ghi `NhatKyThuHoiVe`, có thể dùng lại `khoaVe`); tạo `YeuCauHuyVe` trạng thái `ChoHoanTien`. Gọi lại khi đã có yêu cầu → trả về yêu cầu cũ / 409.
  - `GET /api/Ve/yeu-cau-hoan-tien-cua-toi` → danh sách yêu cầu (STK chỉ hiện `****` + 4 số cuối).
- Admin (`AdminController`, theo đúng mẫu phân quyền hiện có):
  - `GET /api/Admin/yeu-cau-hoan-tien` (lọc theo trạng thái, phân trang như `don-hang`). Hiện STK đã che; chỉ khi admin bấm xem chi tiết một yêu cầu đang `ChoHoanTien` mới giải mã STK đầy đủ để chuyển khoản.
  - `POST /api/Admin/yeu-cau-hoan-tien/{id}/da-hoan` { maGiaoDichHoan, ghiChu } và `/{id}/tu-choi` { ghiChu bắt buộc }. Chỉ chuyển từ `ChoHoanTien`.
  - `gia-ve` (CapNhatGiaVe) nhận thêm `phanTramHoan` (nullable, 0–100); `danh-sach-bieu-gia` trả `phanTramHoan`.
- `vi-ve-cua-toi`: trả thêm `coTheHuy` (bool) để app ẩn/hiện nút. Vé đã thu hồi do hủy sẽ tự biến khỏi ví (hàm đang lọc `HoatDong`).
- KHÔNG sửa `phatHanhVe`, dữ liệu ký ECDSA, QR/TOTP, gói soát vé, `SoatVe*`, offline sync. Lưu ý đưa vào báo cáo: máy soát vé đã tải gói trước khi hủy vẫn nhận vé khi ngoại tuyến; lúc đồng bộ máy chủ đánh dấu `STALE_REVOCATION` (cơ chế có sẵn).

## App hành khách (`Client/`, Expo SDK 58 – đọc `Client/AGENTS.md`)
- Ví vé: với vé `coTheHuy`, thêm nút **"Hủy vé"** → gọi `dieu-kien-huy` → sheet hiển thị điều kiện, số tiền thực trả, % hoàn, **số tiền hoàn**, hạn hủy còn lại.
- Form: ngân hàng, số tài khoản, tên chủ tài khoản, số điện thoại, lý do (tùy chọn) → nút **"Xác nhận hủy vé"** (hỏi xác nhận lần nữa, thao tác không hoàn tác) → thành công: thông báo **"Đã hủy vé – Chờ hoàn tiền"**.
- Thêm mục xem **yêu cầu hoàn tiền** của tôi: trạng thái (Chờ hoàn tiền / Đã hoàn tiền / Từ chối), số tiền, `****1234`, mã giao dịch hoặc lý do từ chối.
- Giữ style giống `ThanhToanMoPhongModal.tsx`; toast dùng `components/Toast`.

## Web Admin (`Admin/src/main.tsx`)
- Trang Biểu giá: thêm ô "% hoàn khi hủy" (để trống = không cho hủy) và cột hiển thị.
- Trang mới **"Yêu cầu hoàn tiền"** (nhóm QUẢN LÝ): bảng danh sách, lọc trạng thái, xem chi tiết, nút "Đã chuyển khoản" (nhập mã giao dịch) / "Từ chối" (nhập lý do). Làm theo mẫu các trang có sẵn trong `main.tsx`.

## Kiểm thử (`Server.Tests/`, DB SQL Server thật như các test khác, dọn dữ liệu trong finally)
- Hủy trong 15 phút, vé chưa quét → thu hồi vé, tạo yêu cầu `ChoHoanTien`, `soTienHoan = phanTramHoan × thực trả`.
- Từ chối: quá 15 phút; vé đã có `LuotDi` hợp lệ; `phanTramHoan` NULL; vé của người khác; gọi hủy lần 2.
- STK được mã hóa (không lưu dạng rõ), giải mã ra đúng; `soTaiKhoanCuoi` đúng.
- Admin chuyển trạng thái: `ChoHoanTien` → `DaHoanTien` cần mã giao dịch; không chuyển được từ trạng thái đã xử lý.
- Chạy `cd Server && dotnet build`, `cd Server.Tests && dotnet test` (3 test lỗi có từ trước, đã liệt kê trong PROMPT_GIA_VE_THEO_VUNG.md), `cd Client && npx tsc --noEmit`, build/typecheck Admin theo script trong `Admin/package.json`. Nếu chạy `npx expo lint` phải hoàn nguyên các thay đổi nó tự tạo (eslint, package.json).

## Không được làm
- Không sửa Word/PDF/drawio. Không revert thay đổi chưa commit khác. Không commit, không push.
- Hỏi người dùng trước khi khởi động lại server dev (http://localhost:5056).

## Báo lại
- Danh sách file đã sửa, API mới, kết quả build/test/tsc. Ghi chú vào `context/HUY_VE_HOAN_TIEN_2026-12-08.md` (chính sách, bảng, API, giới hạn: hoàn tiền xử lý thủ công bởi admin, chưa nối API hoàn tiền của cổng thanh toán).
