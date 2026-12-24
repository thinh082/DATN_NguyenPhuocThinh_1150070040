# SmartBus: bàn giao sang máy mới (24/12/2026)

Thay cho `BAN_GIAO_MAY_MOI_2026-12-20.md`. File này dành cho người hoặc AI tiếp tục làm trên máy mới.

## Cho AI đọc trước

- Đồ án tốt nghiệp đã nộp báo cáo. **Báo cáo đã chốt**, lệch thì sửa code.
- Đang chuẩn bị bảo vệ: ưu tiên giải thích ngắn, đi thẳng vào ý, chỉ đúng chỗ trong code.
- Đọc tiếp: `context/CONTEXT_ON_BAO_VE_2026-12-24.md` (luồng, thuật toán, câu hỏi xoáy) và `BUILD_VA_CHAY.md` (lệnh build, chạy).
- Không in khóa bí mật. Không commit, push khi chưa được yêu cầu.

## 1. ⚠️ Việc làm trên MÁY CŨ trước khi chuyển

`git clone` **chưa đủ**: máy cũ còn 5 commit chưa push và nhiều thay đổi chưa commit (comment đánh dấu, Web Admin, script, SQL 15, file context).

**Chuyển code**, chọn một cách:
- **Chép cả thư mục `D:\SB`** (bỏ `node_modules`, `bin`, `obj`, `Client\android`). Đơn giản và đủ nhất.
- Commit rồi push. Lưu ý `main` trên GitHub từng bị force push lùi về `fd60302` (thấy ngày 23/12), cần hỏi rõ trước khi push.

**Chép tay** (không nằm trong Git):

| Thứ | Vị trí máy cũ | Cần để |
|---|---|---|
| `secrets.json` | `%APPDATA%\Microsoft\UserSecrets\1b22e6fb-5da0-406f-98d0-8b8b35e2e4e6\` | đọc dữ liệu đã mã hóa, ký vé, VNPAY |
| Bản sao CSDL **mới** | tạo bằng lệnh dưới | giữ dữ liệu demo |
| `Client\.env.local` | `D:\SB\Client\` | địa chỉ backend |

```powershell
sqlcmd -S localhost -E -C -Q "BACKUP DATABASE SmartBusDb TO DISK = N'C:\Users\Public\SmartBusDb_20261224.bak' WITH INIT"
```
Bản `SmartBusDb_20261211.bak` trong thư mục nộp bài là bản cũ, chưa có dữ liệu vé tháng và phường xã toàn quốc.

`secrets.json` và file `.bak` chứa khóa và dữ liệu cá nhân: chuyển bằng USB, không đưa lên Git.

## 2. Cài trên máy mới

| Công cụ | Phiên bản |
|---|---|
| .NET SDK | build được `net8.0` (máy cũ dùng 10.0.400), kèm runtime ASP.NET Core 8 |
| Node.js | 22 (máy cũ 22.14.0) |
| SQL Server + `sqlcmd` | instance `localhost`, đăng nhập Windows |
| JDK | 17, đặt `JAVA_HOME` |
| Android SDK | platform 37, build-tools 37, NDK 27.1.12297006, CMake 3.22.1 |
| Khác | MuMu hoặc điện thoại Android, ngrok (chỉ khi demo VNPAY) |

Đặt code ở **`D:\SB`** (đường dẫn ngắn). Đường dẫn dài làm build Android lỗi.

## 3. Dựng lại

### Cách A: giữ dữ liệu cũ (nên dùng)
1. Chép `secrets.json` vào đúng thư mục ở bảng trên.
2. Khôi phục `.bak` thành CSDL `SmartBusDb`.

### Cách B: CSDL trắng
1. Chạy `Server/Database/01` → `15` (lệnh ở `BUILD_VA_CHAY.md` mục 1).
2. Tạo khóa và đăng ký khóa công khai, chạy từ `D:\SB`:
   ```powershell
   dotnet run --project SetupKhoa
   ```
3. Cấu hình VNPAY phải nạp lại, `SetupKhoa` không thay được thông tin của VNPAY.

**Không** tạo khóa mới rồi dùng với `.bak` cũ: CCCD và bí mật TOTP sẽ không giải mã được.

### Sau đó
```powershell
cd D:\SB
dotnet build Server
cd Admin;  npm ci
cd ..\Client;  npm ci
```
`Client\.env.local`: `EXPO_PUBLIC_API_BASE_URL=http://localhost:5056`

App Android phải **build lại** (SQLCipher là thư viện native):
```powershell
powershell -ExecutionPolicy Bypass -File D:\SB\scripts\build_android.ps1 -Device <serial từ adb devices>
```

Chạy hằng ngày:
```powershell
powershell -ExecutionPolicy Bypass -File D:\SB\scripts\chay_demo.ps1
```
Không demo VNPAY thì thêm `-KhongNgrok`. Serial điện thoại và cổng MuMu trên máy mới có thể khác.

## 4. Kiểm tra máy mới đã ổn

| Kiểm | Mong đợi |
|---|---|
| `dotnet build Server` | 0 lỗi |
| `cd Client; npx tsc --noEmit; node --test tests/*.test.mjs` | 27/27 đạt |
| `dotnet test Server.Tests` | lần gần nhất trong phiên Devin 194/196; 2 test tra cứu khẩn cấp cần phiên soát vé đang mở |
| Đăng nhập 3 tài khoản demo | tài khoản ghi ở `BUILD_VA_CHAY.md` mục 6 |
| Luồng demo | xác thực → thẻ miễn phí → quét → đồng bộ → Web Admin |

## 5. Tra code

| Gõ (`Ctrl+Shift+F`) | Ra |
|---|---|
| `// Xử lý Ký số vé` | một chức năng |
| `// T1.` … `// T17.` | cả luồng |
| `// T3.05` | một bước |
| `// HT.` | hàm dùng chung |

## 6. Việc còn treo

- **Thẻ miễn phí hết hạn 31/12/2026** theo script `08_chinh_sach_mien_phi_tuyen.sql`. Chưa kiểm tra CSDL. Demo sau ngày đó phải gia hạn trước.
- Chưa thử build APK release.
- Khóa ký ECDSA từng lộ một phần trong chat: tạo cặp khóa mới sau bảo vệ.
- `D:\SB\context\GHI_CHU_DEMO.md`: ghi chú lời nói 12 bước khi demo.
