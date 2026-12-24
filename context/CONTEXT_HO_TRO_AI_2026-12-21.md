# Context bàn giao cho AI hỗ trợ tiếp – SmartBus DATN (21/12/2026)

Đọc file này trước khi làm bất cứ việc gì. Người dùng: Nguyễn Phước Thịnh (MSSV 1150070040), trả lời bằng **tiếng Việt, ngắn gọn, đi thẳng vào việc** (người dùng không thích trả lời lan man).

## 1. Tình trạng đồ án

- Đề tài: *Xây dựng hệ thống xác thực và quản lý lượt đi xe buýt sử dụng mã QR động, chữ ký số và cơ chế xác thực ngoại tuyến* (SmartBus). GVHD ThS. Từ Thanh Trí.
- **Báo cáo đã nộp và CHỐT – KHÔNG sửa báo cáo.** Nếu code lệch báo cáo thì **sửa code cho khớp báo cáo**.
- Không tự làm các mục báo cáo ghi là "hướng phát triển / hạn chế" (tự động khóa vé khi gian lận, nhật ký từng lần tra cứu khẩn cấp, báo cáo quyết toán Điều 3/Điều 4, lọc ngày khi xuất CSV, VNeID thật, VNPAY live, đo tải). Làm thêm sẽ khiến code lệch báo cáo.
- Sắp/đang phản biện online. Việc chính hiện tại: ôn phản biện, vá chỗ code lệch báo cáo, giữ demo chạy ổn.

## 2. Repo và thư mục

| Thứ | Đường dẫn |
|---|---|
| **Repo làm việc chính (build/chạy/commit ở đây)** | `D:\SB` (clone ngắn, bắt buộc cho build Android vì đường dẫn dài làm CMake/ninja lỗi) |
| Repo cũ (cùng remote, đang chậm hơn `D:\SB` 2 commit) | `D:\mon hoc\DoAnTN\Thinh\SmartBus_Transfer\Project` – không làm ở đây nữa |
| Remote làm việc | `https://github.com/thinh082/DATN_NguyenPhuocThinh_1150070040` |
| Repo nộp bài (chưa cập nhật, người dùng bảo kệ) | `https://github.com/thinh082/NguyenPhuocThinh_1150070040_DATN_11TMDT` |
| Báo cáo PDF đã nộp | `D:\mon hoc\DoAnTN\Thinh\SmartBus_Transfer\Project\word\NopBai_DATN_1150070040\NguyenPhuocThinh_1150070040_BaoCaoDATN.pdf` (112 trang) |
| Thư mục nộp bài + tài liệu ôn | `C:\Users\ADMIN\Downloads\NguyenPhuocThinh_1150070040_NopBai_DATN\` (slide `.pptx` 18 trang, ảnh sơ đồ 300% trong `AnhSoDo_300\`) |
| PDF ôn nghiệp vụ (đã làm) | `...\NopBai_DATN\SmartBus_HieuNghiepVu_XacThuc_KySo_MuaVe.pdf` + nguồn `SmartBus_HieuNghiepVu_nguon.html` |
| Draw.io đầy đủ nhất (46 trang) | `D:\mon hoc\DoAnTN\Thinh\SmartBus_Transfer\Project\word\SmartBus - So do UML va ERD.drawio` |
| Hướng dẫn build/chạy | `D:\SB\BUILD_VA_CHAY.md`, script trong `D:\SB\scripts\` (chưa commit) |
| Ghi chú đối chiếu code – báo cáo | `D:\SB\context\CON_THIEU_SO_VOI_BAO_CAO_2026-12-20.md` |

Đọc text báo cáo: `python` + `fitz` (PyMuPDF), nhớ `PYTHONIOENCODING=utf-8`.

## 3. Kiến trúc tóm tắt

- **Server**: ASP.NET Core 8 Web API + EF Core + SQL Server (`localhost`, DB `SmartBusDb`, Windows auth). Bí mật (JWT, AES, khóa ký ECDSA, `VnPay:*`) nằm trong **.NET user-secrets**, không có trong Git. Không in/commit bí mật.
- **Client**: React Native + Expo SDK 58, development build (SQLCipher native). Một app cho Hành khách + Nhân viên soát vé. Đọc `Client/AGENTS.md` trước khi sửa. **Không dùng `npx expo lint`** (nó tự cài ESLint và sửa `package.json`/lock – repo không dùng ESLint). Kiểm tra bằng `npx tsc --noEmit` và `node --test tests/*.test.mjs`.
- **Admin**: React + Vite + TypeScript (`npm run build`).
- CSDL 34 bảng, 4 nhóm: người dùng & định danh; đơn hàng, thanh toán & vé; mạng lưới tuyến & giá vùng; soát vé & đồng bộ. Script tạo DB: `Server/Database/01…14_*.sql` chạy theo thứ tự.

## 4. Ba luồng trọng tâm (đã rà code, khớp báo cáo)

**Xác thực** (3 nghĩa – đừng lẫn):
1. Đăng nhập: email/SĐT/CCCD + mật khẩu (PasswordHasher PBKDF2), JWT 7 ngày; mỗi request `Program.cs` tra lại DB xem tài khoản còn mở & vai trò chưa đổi.
2. Xác thực định danh: nhập CCCD (mã hóa AES-256-GCM + băm HMAC tra cứu), chọn ảnh CCCD hoặc VNeID/ngân hàng/ví (mô phỏng) → ghi nhận ngay → được cấp **thẻ miễn phí** 134 tuyến (đổi CCCD thì mất xác thực). Khác **hồ sơ ưu tiên** (quản trị viên duyệt → giá ưu đãi vé tính phí).
3. Xác thực vé khi soát (offline 7 bước, `Client/services/soatVeOffline.mjs`): định dạng → gói còn hạn → vé có trong gói/không khóa → chữ ký ECDSA → hạn/tuyến/phạm vi → TOTP ±1 bước → đã dùng.

**Ký số** (`MatMaService.cs`, `SigningKeyService.cs`, `VeService.phatHanhVe`): ký JSON `{v,mv,u,lv,nd,tx,tu,den,mk}` bằng ECDSA P-256 (khóa riêng chỉ ở user-secrets). Mỗi vé có bí mật TOTP riêng (HKDF-SHA256, lưu mã hóa AES-GCM), TOTP HMAC-SHA256 8 số 30 giây. QR = `SMARTBUS:v1:{maVe}:{totp8}:{chuKyBase64}`. Ví lưu vé trong SecureStore để tự sinh QR khi mất mạng.

**Mua vé** (`VeService.taoDonHang`, `VnPayService.cs`): máy chủ tự tính lại giá (giá vùng: số vùng = vùng xuống − vùng lên + 1), kiểm tra hồ sơ ưu tiên, đơn `ChoThanhToan` hạn 30 phút (0 đồng → `MienPhi` phát hành ngay), chống bấm trùng bằng `maYeuCau`. VNPAY: link 15 phút, IPN kiểm HMAC-SHA512 + số tiền, IPN lặp trả `02`, Return chỉ hiển thị. Thanh toán thất bại: giao dịch `ThatBai`, đơn vẫn `ChoThanhToan`, thanh toán lại được. Vé lượt 24h (1 lần), vé tháng 30 ngày, thẻ miễn phí 1 lượt/chuyến.

## 5. Đã sửa trong code (đợt 20–21/12, báo cáo giữ nguyên)

Commit trong `D:\SB`, **chưa push**:
- `d578113` thanh toán mô phỏng thất bại giữ đơn "Chờ thanh toán", thử lại được.
- `cf4bb22` xuất Excel `.xlsx` (`GET /api/Admin/xuat-excel/{loai}`, `Server/Commons/XlsxWriter.cs`) + nút "Xuất Excel" Web Admin.
- `7124c6e` phường/xã toàn quốc 34 tỉnh / 3.319 xã (`Server/Database/14_phuong_xa_toan_quoc.sql`, sinh từ `tools/sinh_phuong_xa_toan_quoc.py`). Báo cáo trang 86 vẫn ghi "168 phường/xã TP.HCM" – nếu bị hỏi: đã bổ sung sau.
- `5e31da5` cấp thẻ miễn phí dùng `sp_getapplock` theo tài khoản → tối đa 1 thẻ kể cả gọi đồng thời (UC08).
- `c66f546` thay minh chứng hồ sơ ưu tiên đang chờ duyệt: `PUT /api/XacThuc/ho-so-uu-tien/{id}/minh-chung` + nút "Thay minh chứng" trong `Client/HoSoHanhKhach.tsx` (UC02 AF1).

Rủi ro đã biết, người dùng chưa yêu cầu sửa: thanh toán mô phỏng luôn bật (không có cờ tắt); VNPAY báo thành công sau khi đơn đã hủy/hết hạn thì chỉ ghi log "Bỏ qua" (thuộc hạn chế "chưa đối soát/hoàn tiền tự động").

## 6. Kiểm thử

- `cd D:\SB; dotnet test Server.Tests` → hiện **194/196**. 2 test `EmergencyLookupAndInspectionTests` fail sẵn do DB thiếu phiên soát vé đang mở (không phải lỗi code). Báo cáo ghi 224/224 (máy chủ 191 + app 27 + admin 6) – **đừng chạy full test trước hội đồng**.
- Test chạy trên SQL Server thật (`SmartBusDb`), tự dọn dữ liệu trong `finally`.
- Quy trình sửa lỗi: viết test tái hiện (fail) → sửa → test đạt → chạy full test.

## 7. Môi trường máy này

- JDK 17 (Temurin, `JAVA_HOME` mức user). Android SDK `%LOCALAPPDATA%\Android\Sdk`: platform-tools, cmdline-tools, platforms 37, build-tools 37, NDK 27.1.12297006, CMake 3.22.1.
- Thiết bị: MuMu `emulator-5554` (đã cài app, chạy OK), điện thoại thật `LZ0A36VNYD5002773` (Nubia, **chưa cài được** vì mất kết nối adb – cần build bản ARM riêng).
- App ↔ backend qua `http://localhost:5056` + `adb reverse tcp:5056` và `tcp:8081` (Metro). `Client/.env.local`: `EXPO_PUBLIC_API_BASE_URL=http://localhost:5056`.
- **ngrok chỉ dùng cho VNPAY** (IPN/Return): `ngrok http --url=celtic-rebuff-trekker.ngrok-free.dev 5056` (tài khoản ngrok acckikitiny@gmail.com). VNPAY sandbox TmnCode `QLWU8WAP`, đã nạp vào user-secrets và bảng `CauHinhCongThanhToan`. Thẻ test NCB `9704198526191432198`, NGUYEN VAN A, 07/15, OTP `123456`.
- Tài khoản demo (mật khẩu `123456`): `thinh@smartbus.vn` (hành khách), `soatve01@smartbus.vn` (soát vé), `admin@smartbus.vn` (quản trị). QR dán xe mẫu: `11111111-1111-1111-1111-111111111111`.
- Lệnh nhanh:
  - Chạy demo: `powershell -ExecutionPolicy Bypass -File D:\SB\scripts\chay_demo.ps1` (thêm `-KhongNgrok` nếu không demo VNPAY)
  - Nối lại máy Android: `...\scripts\ket_noi_thiet_bi.ps1`
  - Build app: `...\scripts\build_android.ps1 -Device <serial>` (chỉ khi đổi native/app.json/máy mới; sửa JS chỉ cần Reload)
- Demo tra cứu khẩn cấp: phải **mở phiên soát vé trước**.

## 8. Ôn phản biện – ý chính đã chuẩn bị

- Câu chốt: *Chữ ký số chứng minh vé THẬT, TOTP chứng minh mã MỚI*; *IPN là nguồn sự thật, Return chỉ hiển thị*; *máy chủ không tin dữ liệu máy khách* (tự tính giá, kiểm tra lại khi đồng bộ).
- Câu xoáy & trả lời trung thực: hai máy offline quét cùng vé → chỉ phát hiện khi đồng bộ (cảnh báo `QUET_TRUNG`, khóa tay; tự khóa là hướng phát triển); gói offline chứa bí mật TOTP (Bảng 2.46: 1 tuyến, 24h, SQLCipher, máy chủ kiểm lại); VNeID mô phỏng; vùng giá chia đều theo mốc; quét trùng 2 máy thật chưa kiểm chứng (chỉ kiểm thử tích hợp); 134 tuyến miễn phí + 24 tính phí = 158; Bảng 3.3 có lỗi chính tả "tuyế".

## 9. Quy tắc làm việc với người dùng

- Ngắn gọn, tiếng Việt, ít bảng/ít chữ khi không cần.
- Không sửa báo cáo/slide trừ khi được yêu cầu; slide giữ nguyên style (Times New Roman), có backup trước khi sửa.
- Không commit bí mật; không push khi chưa được bảo; commit theo kiểu `fix:` / `feat:` tiếng Anh.
- Hỏi lại trước khi làm thêm tính năng ngoài báo cáo.
