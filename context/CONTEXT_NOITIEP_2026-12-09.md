# Context nối tiếp – SmartBus DATN (09/12/2026, tối)

Repo `E:\Project\DATN_NguyenPhuocThinh_1150070040`, nhánh `main`. Người dùng nói tiếng Việt, muốn thay đổi có kiểm soát (báo trước, ghi note), không tự commit/push khi chưa được yêu cầu, Word chỉ ghi đúng những gì code đã làm (không dùng chữ "đề xuất" trong bảng hiện trạng).

## 1. Trạng thái git
- Commit gần nhất trên `origin/main`: `f5a71fe` (sửa Word y10/y11, 204/204) ← `21ced4d` (C1–C5 từ máy khác) ← `c32185f` (giá vùng, hủy vé – hoàn tiền, unit test, Word).
- **CHƯA COMMIT (làm hôm nay trên máy này):**
  - Đo thời gian xác thực trong app soát vé: `Client/services/thongKeThoiGian.mjs` (+ `.d.mts`), `Client/tests/thongKeThoiGian.test.mjs`, sửa `Client/services/khoSoatVe.ts` (cột `verify_ms`, `total_ms`, `layThongKeThoiGian`, `xuatSoDoThoiGianCsv`), `Client/SoatVeScreen.tsx` (thẻ "Thời gian xác thực", nút "Xuất số đo (CSV)").
  - VNPAY sandbox: `Server/Database/13_cau_hinh_vnpay.sql`, `Server/Entities/CauHinhCongThanhToan.cs`, `Server/Services/VnPayService.cs`, `Server/Controllers/ThanhToanController.cs`, sửa `Server/Data/SmartBusDbContext.cs`, `Server/Data/DuLieuKhoiTao.cs` (`NapCauHinhVnPayAsync`), `Server/Program.cs` (DI + nạp cấu hình), `Server.Tests/VnPayTests.cs`, `Client/ThanhToanMoPhongModal.tsx` (nút "Thanh toán qua VNPAY" + hỏi trạng thái 3 s), `Client/services/veService.ts` (`taoUrlVnPay`, `layTrangThaiThanhToan`).
  - Ghi chú: `context/PLAN_CHUP_ANH_VA_SUA_WORD_2026-12-09.md`, `context/PROMPT_CHUP_6_ANH_APP_HANH_KHACH.md`, `context/VNPAY_SANDBOX_2026-12-09.md`, `context/ket_qua_kiem_thu/Server_2026-12-09.trx`, `Client_2026-12-09.tap`, file này.
  - `db_backup/SmartBusDb_20261209.bak` (bị .gitignore, không đẩy).

## 2. Môi trường máy này
- DB local `SmartBusDb` đã chạy script 10, 11, 12, 13. Server khởi động tự mã hóa CCCD (6 người dùng đã mã hóa, 0 bản rõ) và nạp cấu hình VNPAY.
- Backend: `dotnet run --project Server --launch-profile http -- --urls "http://0.0.0.0:5056"` (đang chạy nền, log `C:\Users\nguye\AppData\Local\Temp\server_run2.log`). Web Admin: `cd Admin && npm run dev` → http://localhost:5173 (có thể đã tắt).
- Test gần nhất: **Server 191/191, Client 27/27, Admin 6/6 = 224/224**. Khi server đang chạy bằng Release thì chạy test bằng `-c Debug` (và ngược lại) để tránh khóa file `Server.exe`.
- Tài khoản demo (mật khẩu `123456`): `admin@smartbus.vn`, `soatve01@smartbus.vn`, `thinh@smartbus.vn`.
- Emulator: MuMu `adb 127.0.0.1:16384` (Android 12, x86_64) và `emulator-5554`. **App SmartBus CHƯA được cài trên máy ảo nào** (agy được giao chụp 6 ảnh nhưng phiên đã biến mất, chưa có ảnh mới). `Client/.env.local` = `http://127.0.0.1:5056` → cần `adb -s 127.0.0.1:16384 reverse tcp:5056 tcp:5056` rồi `cd Client && npx expo run:android --device` (dev build, Expo Go không có SQLCipher).

## 3. VNPAY sandbox (đang làm dở)
- Merchant test: `vnp_TmnCode = QLWU8WAP`, URL `https://sandbox.vnpaytest.vn/paymentv2/vpcpay.html`. HashSecret đã lưu trong **user-secrets** (`VnPay:HashSecret`) và trong bảng `CauHinhCongThanhToan` dạng AES-256-GCM. Người dùng đã lỡ dán secret vào chat (sandbox, rủi ro thấp) – KHÔNG đưa vào git.
- Domain ngrok cũ `vindicate-contents-pull.ngrok-free.dev` thuộc tài khoản ngrok khác (ERR_NGROK_320). Đã chuyển sang **`https://celtic-rebuff-trekker.ngrok-free.dev`** (tài khoản ngrok hiện tại `acckikitiny@gmail.com`): user-secrets `VnPay:ReturnUrl`, `VnPay:IpnUrl` và bảng cấu hình đã cập nhật, backend đã khởi động lại.
- **Người dùng còn phải làm:**
  1. `ngrok http --url=celtic-rebuff-trekker.ngrok-free.dev 5056` (trước đó domain này trỏ cổng 5555 của dự án khác). Kiểm tra `https://celtic-rebuff-trekker.ngrok-free.dev/swagger`.
  2. Đổi IPN URL của merchant QLWU8WAP trên trang merchant sandbox thành `https://celtic-rebuff-trekker.ngrok-free.dev/api/ThanhToan/vnpay-ipn` (nếu không sửa được thì đăng ký merchant mới, lưu TmnCode/HashSecret mới bằng user-secrets).
- **Bước tiếp theo (cách 1 – test không cần app):** đăng nhập API bằng `thinh@smartbus.vn`, tạo đơn vé lượt (`POST /api/Ve/tao-don-hang`), gọi `POST /api/ThanhToan/vnpay/tao-url` → gửi link cho người dùng mở trên Edge, trả bằng thẻ NCB test (theo email VNPAY) → kiểm tra ngrok inspector `http://127.0.0.1:4040` có `GET /api/ThanhToan/vnpay-ipn` trả `RspCode 00`, đơn `DaThanhToan`, vé được phát hành. Ca hủy: IPN mã 24 → `ThanhToan` ThatBai, đơn giữ ChoThanhToan. Đã kiểm chứng: URL tạo ra mở được trang "Chọn phương thức thanh toán (Test)" (chữ ký đúng). Chưa kiểm chứng sandbox có tự gọi IPN mỗi giao dịch.
- Sau đó: build app lên MuMu và test nút "Thanh toán qua VNPAY". Tùy chọn cải thiện UX (cách B): `expo-web-browser` `openAuthSessionAsync` + deep link `smartbus://` (cần `scheme` trong app.json, build lại).
- Lỗi có từ trước chưa sửa: thanh toán mô phỏng "Thất bại" gán `DonHang.trangThai='ThatBai'` nhưng `CK_DonHang_trangThai` không cho phép.

## 4. Kế hoạch chụp ảnh + sửa Word (`context/PLAN_CHUP_ANH_VA_SUA_WORD_2026-12-09.md`)
- Giai đoạn 0: **xong** (backup DB, script 12, test, đo p95 trong app, chạy hệ thống).
- Giai đoạn 1: chụp 17 ảnh (6 app hành khách – prompt `context/PROMPT_CHUP_6_ANH_APP_HANH_KHACH.md`, 3 app soát vé, 8 Web Admin) → **chưa làm**. Ví vé có FLAG_SECURE nên ảnh QR có thể ra đen.
- Giai đoạn 2: thực nghiệm T1 (2 máy cùng quét 1 vé khi mất mạng), T2 (≥ 100 lần quét, trung bình/p95 – dùng nút "Xuất số đo"), T3 (chặn chụp màn hình bản release), T4 (khóa thiết bị khi còn lượt chưa đồng bộ) → **chưa làm**.
- Giai đoạn 3: sửa Word (17 việc, giao Codex) → **chưa làm**. Ngoài danh sách trong plan, bổ sung thêm: chức năng thanh toán VNPAY sandbox (bảng `CauHinhCongThanhToan`, IPN/Return, HMAC-SHA512, Use Case/Sequence mua vé), số liệu test 224/224 (VnPayTests 14 ca), nhóm "Tính giá theo chặng/vùng" và "thanh toán trực tuyến" trong phần hạn chế phải cập nhật lại cho đúng hiện trạng.
- Lỗi Word đã phát hiện cần sửa: đoạn "Các ràng buộc chống trùng lặp…" nằm lạc giữa MỤC LỤC và DANH MỤC SƠ ĐỒ; 3 dòng `[Chèn ảnh: …]` ở chương 3; mâu thuẫn "chặn chụp màn hình" giữa Tóm tắt/Kết luận và Bảng 3.3; Tóm tắt nói "hoàn thiện đầy đủ luồng nghiệp vụ"; Bảng 3.1 ghi 174/204 (nay 191 server, tổng 224); Bảng 2.15 NguoiDung thiếu `cccdMaHoa`, `cccdBam`; Bảng 2.46 thiếu dòng bí mật TOTP lưu SecureStore trên máy hành khách; chưa có UC tra cứu khẩn cấp (sơ đồ đã vẽ sẵn `Hinh_2_07…`, `Hinh_2_16…`), Deployment chưa chèn vào 2.3; chưa ghi mở khóa vé, khóa tài khoản, quản lý thiết bị, khởi tạo chuyến ngày mới, lộ trình 2 chiều/phiên bản, báo cáo; kết luận thiếu "chưa đối soát giao dịch tài chính".

## 5. Góp ý hội đồng – còn mở
- Ý 3 (2 máy thật), 5 (xác thực định danh: chưa có admin duyệt ảnh CCCD), 7 (chưa có thời hạn lưu trữ/xóa, chưa ghi nhật ký mỗi lần tra cứu khẩn cấp), 8 (đối soát giao dịch; thanh toán thật nay có VNPAY sandbox), 10 (thẻ miễn phí 1 lượt/chuyến chỉ kiểm tra trong code), 12 (p95 chưa đo), 13 (chưa rà thuật ngữ). Checklist `context/GOP_Y_HOI_DONG_2026-12-07.md` đã cũ, cần cập nhật.
