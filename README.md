# SmartBus

Hệ thống vé xe buýt điện tử: hành khách mua vé và mở QR động trên app, nhân viên soát vé kể cả khi mất mạng, quản trị viên quản lý trên web.

## Cấu trúc

| Thư mục | Nội dung |
| --- | --- |
| `Server/` | Backend ASP.NET Core 8, SQL Server. Script tạo CSDL trong `Server/Database/` |
| `Admin/` | Web quản trị React + Vite |
| `Client/` | App mobile Expo (React Native) cho hành khách và nhân viên soát vé |
| `SetupKhoa/` | Công cụ tạo khóa JWT, khóa mã hóa và khóa ký số cho môi trường demo |

## Yêu cầu

.NET SDK 8, Node.js 22, SQL Server 2019+, Android SDK + JDK 17 (để build app Android).

## Chạy

1. **CSDL**: chạy lần lượt các file trong `Server/Database/` theo số thứ tự, ví dụ:
   ```powershell
   sqlcmd -S localhost -E -C -b -I -f i:65001 -i "Server/Database/01_khoi_tao_SmartBusDb.sql"
   sqlcmd -S localhost -E -C -b -I -f i:65001 -d SmartBusDb -i "Server/Database/02_goi_soat_ve.sql"
   ```
2. **Khóa**: `dotnet run --project SetupKhoa`
3. **Backend**: `dotnet run --project Server --launch-profile http -- --urls "http://0.0.0.0:5056"` (Swagger: `http://localhost:5056/swagger`)
4. **Web admin**: `cd Admin && npm ci && npm run dev` → `http://localhost:5173`
5. **Mobile**: `cd Client && npm ci`, đặt `EXPO_PUBLIC_API_BASE_URL=http://<IP máy chủ>:5056`, rồi `npx expo run:android --device`

## Tài khoản demo

Mật khẩu chung `123456`: `admin@smartbus.vn` (quản trị), `thinh@smartbus.vn` (hành khách), `soatve01@smartbus.vn` (nhân viên).
