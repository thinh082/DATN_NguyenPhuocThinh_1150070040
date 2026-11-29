# SETUP SMARTBUS TRÊN MÁY MỚI (cập nhật 29/11/2026)

> Context ngắn cho người/agent dựng lại dự án trên máy khác. Chi tiết lệnh gốc xem `README.md`; bối cảnh đồ án xem `CONTEXT_22112026_NOITIEP.md` và `context/HANDOFF.md`.

## 1. Lấy code

```powershell
git clone https://github.com/thinh082/DATN_NguyenPhuocThinh_1150070040.git
cd DATN_NguyenPhuocThinh_1150070040
```

- `main`: đầy đủ code + `word/` (báo cáo, slide, draw.io) + `context/`.
- `source-code-datn`: chỉ source code (bản nộp GVHD). Không merge ngược vào `main`.
- Không có trong repo (phải chép tay nếu cần): `mp3/`, file `.zip` nộp bài, backup DB `.bak` (`E:\SQL Server\...\Backup\SmartBusDb_*.bak`), `.env.local`, user-secrets.

## 2. Cài công cụ (Windows)

| Công cụ | Phiên bản |
| --- | --- |
| Git | bất kỳ |
| .NET SDK | 8.x (máy cũ có 10.0.302 vẫn build được net8.0) |
| Node.js + npm | 22.13+ (máy cũ: 22.15.0) |
| SQL Server | 2019+ kèm SSMS hoặc `sqlcmd` (Windows Authentication) |
| Android (soát vé offline) | JDK + Android SDK hợp Expo SDK 58, `adb` |
| Redis | tùy chọn, không có thì đọc thẳng SQL Server |

## 3. Database

Chạy từ gốc repo, theo đúng thứ tự (05, 07, 08 cần `-I`; **chạy lại 05 sau 08**):

```powershell
$S = "localhost"   # đổi nếu instance khác, ví dụ "localhost\SQLEXPRESS"
sqlcmd -S $S -E -C -b -f i:65001 -i "Server/Database/01_khoi_tao_SmartBusDb.sql"
sqlcmd -S $S -E -C -b -f i:65001 -d SmartBusDb -i "Server/Database/02_goi_soat_ve.sql"
sqlcmd -S $S -E -C -b -f i:65001 -d SmartBusDb -i "Server/Database/03_tep_minh_chung.sql"
sqlcmd -S $S -E -C -b -f i:65001 -d SmartBusDb -i "Server/Database/04_seed_134_tuyen_NQ09_2026.sql"
sqlcmd -S $S -E -C -b -I -f i:65001 -d SmartBusDb -i "Server/Database/05_seed_chuyen_xe_134_tuyen.sql"
sqlcmd -S $S -E -C -b -f i:65001 -d SmartBusDb -i "Server/Database/06_dia_chi_va_xac_thuc_dinh_danh.sql"
sqlcmd -S $S -E -C -b -I -f i:65001 -d SmartBusDb -i "Server/Database/07_du_lieu_demo_co_dau.sql"
sqlcmd -S $S -E -C -b -I -f i:65001 -d SmartBusDb -i "Server/Database/08_chinh_sach_mien_phi_tuyen.sql"
sqlcmd -S $S -E -C -b -I -f i:65001 -d SmartBusDb -i "Server/Database/05_seed_chuyen_xe_134_tuyen.sql"
```

- Bắt buộc `-f i:65001` để giữ dấu tiếng Việt.
- Kết quả: 158 tuyến = 109 (NQ09 Điều 3) + 25 (Điều 4) + 24 tính phí.
- Nếu instance không phải `localhost`, đặt lại chuỗi kết nối:
  ```powershell
  dotnet user-secrets set "ConnectionStrings:DefaultConnection" "Server=localhost\SQLEXPRESS;Database=SmartBusDb;Trusted_Connection=True;TrustServerCertificate=True" --project Server
  ```
- Muốn dùng lại dữ liệu máy cũ thì restore file `.bak`, nhưng phải chép kèm user-secrets của máy cũ (mục 4), nếu không chữ ký/TOTP của vé cũ sẽ không xác minh được.

## 4. Khóa bảo mật (user-secrets)

```powershell
dotnet run --project tools/SmartBus.KeySetup
```

- Tạo `JwtSettings:SecretKey`, `Security:TotpEncryptionKey`, `Security:SigningPrivateKey` vào .NET user-secrets (UserSecretsId `1b22e6fb-5da0-406f-98d0-8b8b35e2e4e6`) và đăng ký public key vào bảng `KhoaKySo`. Chạy lần 2 không đổi khóa.
- Khóa nằm ở `%APPDATA%\Microsoft\UserSecrets\1b22e6fb-5da0-406f-98d0-8b8b35e2e4e6\secrets.json`, không commit lên Git.
- Cloudinary (tùy chọn): `Storage:Cloudinary:CloudName|ApiKey|ApiSecret` qua user-secrets. Không cấu hình thì lưu minh chứng trên đĩa.

## 5. Chạy 3 thành phần (3 terminal tại gốc repo)

```powershell
# Backend (giữ cổng 5056 cho khớp proxy Vite)
dotnet run --project Server --launch-profile http -- --urls "http://0.0.0.0:5056"
# Swagger: http://localhost:5056/swagger

# Web Admin
cd Admin; npm ci; npm run dev        # http://localhost:5173

# Mobile
cd Client; npm ci
# tạo Client/.env.local với IP LAN của máy mới:
#   EXPO_PUBLIC_API_BASE_URL=http://<IP_MAY_MOI>:5056
npx expo start
```

- **Bắt buộc đặt `EXPO_PUBLIC_API_BASE_URL`**: mặc định trong `Client/services/api.ts` là cổng 5000 (emulator `10.0.2.2:5000`), không khớp backend 5056. Emulator dùng `http://10.0.2.2:5056`.
- Lấy IP: `ipconfig` (IPv4 Wi-Fi). Điện thoại mở được `http://<IP>:5056/swagger` là thông. Có thể phải mở Windows Firewall (profile Private) cho cổng 5056.
- Đọc `Client/AGENTS.md` trước khi sửa mobile: dùng `npx expo install`, không sửa tay `android/`/`ios/`. App điều hướng bằng state trong `App.tsx`, không dùng Expo Router.

## 6. Soát vé ngoại tuyến (Android thật)

- Expo Go **không có SQLCipher** → cần development build: trong `Client` chạy `npx expo run:android --device`.
- Báo "Unable to load script": `adb -s <SERIAL> reverse tcp:8081 tcp:8081` rồi Reload.
- Mở phiên soát vé **sau khi** hành khách đã mua vé/xác thực định danh (gói offline chỉ chứa vé có lúc tải, không tự làm mới giữa phiên).
- Thiết bị máy cũ: emulator `SmartBus_API31` (Android 12) làm máy hành khách; nubia Z2472 (Android 15) làm máy soát vé.

## 7. Tài khoản demo (mật khẩu `123456`)

| Vai trò | Tài khoản |
| --- | --- |
| Quản trị | `admin@smartbus.vn` |
| Nhân viên soát vé | `soatve01@smartbus.vn` |
| Hành khách | `thinh@smartbus.vn` |

QR xe demo: `11111111-1111-1111-1111-111111111111`. Trên DB mới dựng từ script, `thinh@smartbus.vn` có thể chưa xác thực định danh/chưa có thẻ miễn phí như máy cũ → xác thực lại trong app (Hồ sơ cá nhân → Xác thực VNeID).

## 8. Kiểm tra sau khi dựng

```powershell
dotnet build Server
cd Client; npx tsc --noEmit; node --test tests/soatVeOffline.test.mjs
cd ../Admin; npm run build
```

- `dotnet test Server.Tests` **ghi vào DB thật `SmartBusDb`** → backup DB trước hoặc dùng DB riêng. Lần chạy đủ gần nhất (37 pass) là trước các thay đổi ngày 22/11, chưa chạy lại.

## 9. Việc còn mở về code (từ context cũ, chưa xác minh lại)

- Dashboard Admin và xuất CSV áp dụng bộ lọc khác nhau → số liệu có thể lệch.
- Khôi phục đăng nhập khi mở app lúc không có mạng: `docs/soat-ve-offline.md` ghi chưa có, báo cáo nghiệm thu 15/11 ghi đã có (≤ 24 giờ) → cần thử trên máy thật.
- Sửa `khoiPhucPhienDangNhap` (`Client/services/xacThucService.ts`) mới qua typecheck, chưa thử trên máy.
- Chưa đo thời gian xác thực offline (p95), chưa thử 2 máy cùng offline quét một vé, chưa kiểm chứng chặn chụp màn hình trên bản release.
- Chưa làm: giá theo chặng, làm mới gói soát vé giữa phiên, báo cáo lượt đi theo Điều 3/Điều 4/tính phí. Thanh toán, VNeID, ngân hàng, ví điện tử là mô phỏng.

## 10. Nguyên tắc

- Backup trước khi sửa `.docx` hoặc DB; không cho nhiều agent sửa Word cùng lúc.
- Không force push, không xóa DB/file gốc khi chưa hỏi chủ dự án.
- Không commit secrets, `.env.local`, file `.bak`.
