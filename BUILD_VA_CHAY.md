# Build và chạy SmartBus (cập nhật 21/12/2026)

Mọi lệnh chạy trong **`D:\SB`** (đường dẫn ngắn – bắt buộc cho build Android). Thư mục cũ `D:\mon hoc\...\Project` không dùng nữa.

## 0. Chạy nhanh toàn bộ (dùng hằng ngày)

1. Mở **MuMu** và/hoặc cắm **điện thoại** (bật USB debugging, bấm "Allow").
2. Chạy:
   ```powershell
   powershell -ExecutionPolicy Bypass -File D:\SB\scripts\chay_demo.ps1
   ```
   Mở 5 cửa sổ: **Backend :5056**, **Web Admin :5173**, **Metro :8081**, **ngrok** (VNPAY), **giữ kết nối Android** (tự `adb reverse` lại mỗi 5 giây). Không demo VNPAY: thêm `-KhongNgrok`.
3. Mở app SmartBus trên MuMu/điện thoại. Web Admin: http://localhost:5173 · Swagger: http://localhost:5056/swagger

Sửa code: **Backend** → tắt cửa sổ Backend rồi chạy lại; **Web Admin** → F5 trình duyệt; **Mobile** → bấm Reload trong app (không build lại).

## 1. Backend (ASP.NET Core 8)

```powershell
cd D:\SB
dotnet build Server                                                    # build
dotnet run --project Server --launch-profile http -- --urls "http://0.0.0.0:5056"   # chạy
dotnet test Server.Tests                                               # kiểm thử (194/196; 2 test tra cứu khẩn cấp cần phiên soát vé đang mở)
dotnet publish Server -c Release -o D:\SB\publish\Server               # đóng gói bản phát hành
```

CSDL mới (máy khác): chạy lần lượt `Server/Database/01_…sql` → `15_…sql`:
```powershell
sqlcmd -S localhost -E -C -b -f i:65001 -i D:\SB\Server\Database\01_khoi_tao_SmartBusDb.sql
Get-ChildItem D:\SB\Server\Database\*.sql | Where-Object Name -ne '01_khoi_tao_SmartBusDb.sql' | Sort-Object Name | ForEach-Object { sqlcmd -S localhost -E -C -b -f i:65001 -d SmartBusDb -i $_.FullName }
```
Khóa bí mật (JWT, AES, ký số, `VnPay:*`) nằm trong `dotnet user-secrets` của project `Server`, không có trong Git.

## 2. Web Admin (React + Vite)

```powershell
cd D:\SB\Admin
npm ci                 # lần đầu / sau khi pull
npm run dev            # chạy dev: http://localhost:5173 (proxy /api sang :5056)
npm run build          # kiểm tra TypeScript + đóng gói ra Admin\dist
```

## 3. Mobile (React Native 0.88 + Expo SDK 58)

`Client/.env.local`: `EXPO_PUBLIC_API_BASE_URL=http://localhost:5056` (app gọi Backend qua `adb reverse`).

```powershell
cd D:\SB\Client
npm ci                                            # lần đầu / sau khi pull
npx expo start --dev-client --port 8081           # Metro (phải chạy thì app bản debug mới mở được)
npx tsc --noEmit                                  # kiểm tra TypeScript
node --test tests/*.test.mjs                      # kiểm thử app (27 ca)
```
Không dùng `npx expo lint` (nó tự cài ESLint và sửa `package.json`).

### Nối máy Android với máy tính
```powershell
adb devices                                                          # xem serial
powershell -ExecutionPolicy Bypass -File D:\SB\scripts\ket_noi_thiet_bi.ps1   # adb reverse 5056 + 8081 cho mọi máy (1 lần)
powershell -ExecutionPolicy Bypass -File D:\SB\scripts\giu_ket_noi.ps1        # chạy nền, tự nối lại khi mất
```
MuMu không hiện trong `adb devices`: `adb connect 127.0.0.1:16384` (hoặc cổng ADB trong cài đặt MuMu).

### Build + cài app bản debug (chỉ khi máy mới / gỡ app / đổi thư viện native hoặc `app.json`)
Bật Metro trước, rồi:
```powershell
# MuMu (x86_64)
powershell -ExecutionPolicy Bypass -File D:\SB\scripts\build_android.ps1 -Device emulator-5554
# Điện thoại thật (ARM)
powershell -ExecutionPolicy Bypass -File D:\SB\scripts\build_android.ps1 -Device LZ0A36VNYD5002773
```
Lần đầu mỗi loại mất vài phút. Lỗi lạ sau khi đổi thư viện: `cd D:\SB\Client; npx expo prebuild --clean --platform android` rồi build lại.

### Build bản release (APK chạy độc lập, không cần Metro) – chưa chạy thử trên máy này
```powershell
cd D:\SB\Client
npx expo run:android --variant release --device emulator-5554
```
APK nằm ở `Client\android\app\build\outputs\apk\release\`. Phát cho máy khác (không cắm cáp) thì phải đổi `EXPO_PUBLIC_API_BASE_URL` sang địa chỉ Backend công khai (ngrok/máy chủ) trước khi build.

## 4. VNPAY (chỉ khi demo thanh toán)

```powershell
ngrok http --url=celtic-rebuff-trekker.ngrok-free.dev 5056
```
VNPAY gọi IPN/Return về qua ngrok; app vẫn gọi Backend qua localhost. Thẻ test NCB `9704198526191432198`, NGUYEN VAN A, 07/15, OTP `123456`.

## 5. Sự cố thường gặp

| Hiện tượng | Xử lý |
|---|---|
| App báo "Ngoại tuyến" dù máy có mạng | Chạy `ket_noi_thiet_bi.ps1` (hoặc để `giu_ket_noi.ps1` chạy nền) |
| Sửa code mà app không đổi | Bấm Reload; vẫn không đổi thì tắt hẳn app rồi mở lại |
| "Unable to load script" | Metro chưa chạy hoặc mất `adb reverse` 8081 |
| Máy soát vé báo 404 khi cập nhật gói | Phiên cũ không còn trên máy chủ – app tự đóng, mở phiên mới |
| Tra cứu khẩn cấp lỗi | Phải mở phiên soát vé trước |

## 6. Thông tin demo

- Tài khoản (mật khẩu `123456`): `thinh@smartbus.vn` (hành khách), `soatve01@smartbus.vn` (soát vé), `admin@smartbus.vn` (quản trị).
- QR dán xe mẫu: `11111111-1111-1111-1111-111111111111`.
- Máy cần có: JDK 17 (`JAVA_HOME`), Android SDK (platform 37, build-tools 37, NDK 27.1.12297006, CMake 3.22.1), .NET 8 SDK, Node.js, SQL Server, ngrok.
