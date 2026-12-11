# Context nối tiếp – Sửa slide, quay video demo và hoàn tất nộp bài (11/12/2026)

Máy mới dùng để: sửa slide + **quay video demo** (đã có MuMu emulator, ngrok). Làm theo **mục 6** để dựng đầy đủ môi trường trước khi quay.

Hạn nộp: **23h00 ngày 12/12/2026**, gửi email dklien@hcmunre.edu.vn (Cc tuthanhtri@hcmunre.edu.vn).
Hồ sơ gồm: link GitHub (README, GVHD truy cập được), CSDL/dataset, hướng dẫn cài đặt, báo cáo Word + PDF, báo cáo giải trình, video demo.

## 1. Đã xong (trên máy cũ)

| Hạng mục | Trạng thái | Vị trí |
| --- | --- | --- |
| Báo cáo DATN Word + PDF (112 trang) | Xong | `word/NopBai_DATN_1150070040/NguyenPhuocThinh_1150070040_BaoCaoDATN.docx/.pdf` |
| Báo cáo giải trình | Xong | `word/NopBai_DATN_1150070040/NguyenPhuocThinh_1150070040_BaoCaoGiaiTrinh.docx/.pdf` |
| Repo nộp bài mới | Đã tạo **trên máy cũ**, 1 commit, **chưa push** | `E:\Project\NguyenPhuocThinh_1150070040_DATN_11TMDT` (Server, Client, Admin, SetupKhoa, README; không có Server.Tests) |
| Backup CSDL | Xong (12 MB, đã RESTORE VERIFYONLY) | `E:\Project\NguyenPhuocThinh_1150070040_NopBai_DATN\CSDL_va_DuLieu\SmartBusDb_20261211.bak` (máy cũ, không có trong git) |
| Folder nộp bài | Đã có báo cáo, giải trình, CSDL + dataset (`xe_buyt_tphcm_2025.xlsx`, NQ09), file link | `E:\Project\NguyenPhuocThinh_1150070040_NopBai_DATN` (máy cũ) |

Repo mới và folder nộp bài **chỉ nằm trên máy cũ**. Repo GitHub mới dự kiến: `https://github.com/thinh082/NguyenPhuocThinh_1150070040_DATN_11TMDT` (tạo repo trống trên GitHub rồi `git remote add origin <URL>` + `git push -u origin main` từ máy cũ).

## 2. Còn thiếu

1. **Sửa slide** (mục 3) – làm trên máy khác.
2. **Quay lại video demo** (mục 4) – video cũ trên Drive từ 22/11, chưa có VNPAY, giá theo chặng, hủy vé.
3. Push repo mới, cập nhật `Link_GitHub_va_Video_Demo.txt` (dòng video đang ghi "CAP NHAT SAU KHI QUAY LAI VIDEO"), chép slide mới vào folder nộp bài, gửi email.
4. Tùy chọn: sửa lỗi thanh toán mô phỏng "Thất bại" (gán `DonHang.trangThai='ThatBai'` vi phạm `CK_DonHang_trangThai`; nên giữ đơn `ChoThanhToan` như luồng VNPAY).
5. Lỗi nhỏ trong báo cáo: Bảng 3.3, dòng "Quét mã QR dán trên xe" ghi "Nhận đúng xe, **tuyế.**" (thiếu chữ). Nếu sửa Word thì xuất lại PDF và cập nhật mục lục.

## 3. Slide cần sửa

File nên sửa: `word/NopBai_DATN_1150070040/NguyenPhuocThinh_1150070040_Slide.pptx` (14 slide, bản đã bỏ thuật ngữ code). Bản `word/SmartBus - Slide Bao Ve DATN (Chuan).pptx` là bản khác còn thuật ngữ code (EF Core, `SMARTBUS:v1:{maVe}...`), không dùng. Sửa xong xuất PDF cùng tên.

| Slide | Hiện tại | Sửa thành |
| --- | --- | --- |
| 1 | "tháng 11 năm 2026" | "tháng 12 năm 2026" |
| 3 | Ô số liệu "Offline < 300ms" | Bỏ con số (báo cáo ghi **chưa đo p95**). Ví dụ: "Xác thực ngoại tuyến 5 lớp trên kho mã hóa SQLCipher" |
| 3 | Phân hệ hành khách: "mua vé 24 tuyến tính phí" | Thêm "giá theo chặng (vùng), thanh toán VNPAY sandbox, hủy vé – yêu cầu hoàn tiền" |
| 3 | Web Admin | Thêm "duyệt hoàn tiền, quản lý thiết bị soát vé, khóa/mở khóa vé, đơn hàng VNPAY" |
| 4 | "SQL Server gồm 30 bảng" | "34 bảng". Thêm "Cổng thanh toán VNPAY sandbox (HMAC-SHA512, IPN)" và "Mã hóa CCCD AES-256-GCM" |
| 5 | Hình Use Case cũ | Thay `word/diagrams/Hinh_2_01_UseCase_TongQuat.png` (Sơ đồ 2.2, đã có UC thanh toán VNPAY + tác nhân Cổng VNPAY) |
| 6, 7 | Nội dung mật mã / soát vé 5 lớp | Giữ, chỉ rà lại cho khớp báo cáo |
| 8 | ERD cũ (30 bảng) | Thay bằng ERD 4 nhóm: `word/diagrams/Hinh_ERD_1_NguoiDung_DinhDanh.png`, `Hinh_ERD_2_DonHang_ThanhToan_Ve.png`, `Hinh_ERD_3_MangLuoi_GiaVung.png`, `Hinh_ERD_4_SoatVe_DongBo.png` (Sơ đồ 2.26–2.29). Có thể dùng 1 hình đại diện + ghi "34 bảng, 4 nhóm" |
| **Mới** (sau 8) | – | Slide "Thanh toán VNPAY sandbox": `word/diagrams/Hinh_Seq_ThanhToan_VNPAY.png` (Sơ đồ 2.14) hoặc `Hinh_Activity_ThanhToan_VNPAY.png` (2.6); ảnh `word/screenshots/Word_VNPAY_App.png`, `Word_VNPAY_Web.png`, `Word_VNPAY_Return.png`. Ý chính: đơn chỉ chuyển "đã thanh toán" khi máy chủ nhận IPN hợp lệ; đơn 20347 mã 00 → phát hành 1 vé; đơn 20348 mã 24 → giao dịch thất bại, đơn giữ chờ thanh toán; gửi lại IPN → mã 02, không phát hành thêm vé |
| **Mới** (tùy chọn) | – | Slide "Giá theo chặng và hủy vé – hoàn tiền": `word/screenshots/App_10_ChiTietTuyen_ChonChang.png`, `Word_HuyVe_3anh.png`, `Admin_06_YeuCauHoanTien.png`; hoàn 90% trong 15 phút |
| 9 | Ảnh app hành khách | Giữ hoặc thay bằng ảnh mới trong `word/screenshots/App_*.png` |
| 10 | Tiêu đề "Nubia **Z2472**" | Báo cáo ghi **Nubia A36** (Bảng 3.3, mục 3.1). Thống nhất tên máy với báo cáo |
| 11 | Bảng kiểm thử cũ (9/9, 2/2, 15/15) | Thay bằng Bảng 3.1 mới (dưới) |
| 12 | Bảng thử nghiệm thiết bị cũ (có dòng chụp màn hình, ghi "chưa đo thời gian") | Thay bằng Bảng 3.3 mới (dưới). Có thể thêm 3–4 dòng tiêu biểu của Bảng 3.2 (TC-07, TC-09, TC-11, TC-12) |
| 13 | "Kiểm thử 15/15", "thanh toán mô phỏng", hướng phát triển "tích hợp VNPay, giá theo chặng" | Sửa theo mục Kết luận bên dưới (VNPAY và giá theo chặng **đã làm**) |
| Chân trang | "x / 14" | Đánh lại số trang nếu thêm slide |

### Bảng 3.1 (báo cáo) – Kết quả kiểm thử tự động

| Hạng mục | Kết quả |
| --- | --- |
| Mật mã: 6 vector TOTP RFC 6238, dung sai T±1/T±2, ECDSA P-256, AES-256-GCM, HKDF-SHA256 | 37/37 |
| Xác thực QR ngoại tuyến: HOP_LE, SAI_TOTP, QR_KHONG_HOP_LE, VE_HET_HAN, SAI_TUYEN, SAI_CHU_KY | 25/25 |
| Giá vùng (29), hủy vé hoàn 90% trong 15 phút (17), che số CCCD/SĐT (6) | 52/52 |
| Mã hóa và che số CCCD | 3/3 |
| Chữ ký VNPAY HMAC-SHA512 | 8/8 |
| **Tổng toàn hệ thống** (máy chủ 191, ứng dụng di động 27, Web quản trị 6) | **224/224 (100%)** |

### Bảng 3.3 (báo cáo) – Thử nghiệm trên Nubia A36 (đều "Đạt")

Quét QR dán trên xe (tuyến miễn phí mở thẻ, tuyến tính phí hiện giá); soát vé khi tắt mạng; quét lại trên cùng máy bị từ chối kể cả khi QR đổi mã; hai máy cùng quét một vé khi mất mạng (kiểm thử tích hợp: 1 lượt hợp lệ + 1 cảnh báo); bấm mua nhiều lần chỉ phát hành 1 vé; kết nối lại và đồng bộ; thẻ miễn phí trên tuyến tính phí (tuyến 05) bị từ chối; mất mạng giữa phiên chuyển ngoại tuyến sau khoảng 10 giây.

### Kết luận (slide 13) – theo báo cáo

- Kết quả: đã cài đặt mua vé và thanh toán qua VNPAY sandbox, phát hành vé ký số, soát vé ngoại tuyến, đồng bộ phát hiện quét trùng, hủy vé – hoàn tiền; 134 tuyến miễn phí theo NQ09 + 24 tuyến tính phí (158 tuyến); 224/224 ca kiểm thử tự động.
- Hạn chế: VNeID, thẻ ngân hàng, ví điện tử là mô phỏng; VNPAY mới ở sandbox, chưa đối soát giao dịch tài chính; ranh giới vùng chia đều theo số mốc lộ trình (nguồn dữ liệu chưa công bố); chưa đo p95 thời gian xác thực; chưa thử hai điện thoại thật cùng quét khi mất mạng; chưa có nhật ký tra cứu khẩn cấp, chưa quy định thời hạn lưu trữ dữ liệu.
- Hướng phát triển: chuyển VNPAY sang môi trường thật, đối soát và API hoàn tiền tự động; kết nối VNeID mức 2, đọc CCCD gắn chip NFC; đo kiểm quy mô lớn.

**Nguyên tắc:** chỉ ghi những gì báo cáo đã ghi, không thêm số liệu chưa đo.

## 4. Kịch bản video demo (8–12 phút)

1. Giới thiệu đề tài, kiến trúc 3 phân hệ.
2. App hành khách: định danh (mô phỏng VNeID) → thẻ miễn phí, QR động 30 giây → tra cứu tuyến → mua vé tuyến tính phí theo chặng → thanh toán VNPAY sandbox (thành công và hủy) → hủy vé, yêu cầu hoàn tiền.
3. App soát vé: tải gói kiểm tra → tắt mạng → quét vé hợp lệ, quét lại bị từ chối, thẻ miễn phí trên tuyến tính phí bị từ chối → bật mạng, đồng bộ → tra cứu khẩn cấp.
4. Web Admin: bảng điều khiển, tuyến/chính sách, nhật ký soát vé, cảnh báo, hoàn tiền, đơn hàng VNPAY.
5. (Tùy chọn) chạy kiểm thử tự động.

Chạy VNPAY cần ngrok trỏ về cổng 5056 và user-secrets `VnPay:*` (xem `context/VNPAY_SANDBOX_2026-12-09.md`). Không để lộ chuỗi bí mật trong video.

## 5. Lưu ý về repo

- Repo cũ (repo này) không dùng để nộp. Trên `origin/main` có 2 commit cũ chứa dòng `Co-Authored-By` nên GitHub hiện thêm contributor; muốn xóa phải viết lại lịch sử + force push (chưa làm). Có thể chuyển repo cũ sang Private.
- Repo mới đã sạch: 1 commit, tác giả `thinh082`, không có file cấu hình công cụ AI.
- Không commit secret, `.env.local`, file `.bak`.

## 6. Setup máy mới để quay video demo

Dùng **repo này** (`DATN_NguyenPhuocThinh_1150070040`, nhánh `main`): có đủ code mới nhất (VNPAY, giá theo chặng, hủy vé, mã hóa CCCD) giống repo nộp bài. Repo nộp bài mới chưa có trên GitHub.

### 6.1. Chép tay từ máy cũ (KHÔNG qua git; chép USB/Drive riêng, xong thì xóa bản trên Drive)

| File | Máy cũ | Chép vào máy mới |
| --- | --- | --- |
| `secrets.json` (khóa ký vé, JWT, khóa AES, VNPAY HashSecret, Cloudinary) | `%APPDATA%\Microsoft\UserSecrets\1b22e6fb-5da0-406f-98d0-8b8b35e2e4e6\secrets.json` | Cùng đường dẫn (tạo thư mục nếu chưa có) |
| Backup CSDL | `E:\Project\NguyenPhuocThinh_1150070040_NopBai_DATN\CSDL_va_DuLieu\SmartBusDb_20261211.bak` | Thư mục Backup của SQL Server máy mới |

Phải dùng **cả hai cùng nhau**: dữ liệu trong `.bak` (vé, CCCD, cấu hình VNPAY) được mã hóa/ký bằng khóa trong `secrets.json`. **Không chạy `SetupKhoa`** khi dùng cách này.

### 6.2. Công cụ cần có

| Công cụ | Phiên bản (máy cũ) | Kiểm tra |
| --- | --- | --- |
| Git | bất kỳ | `git --version` |
| .NET SDK | 8.x trở lên | `dotnet --version` |
| Node.js | 22.15 | `node -v` |
| SQL Server | 2019 (15.x) trở lên + `sqlcmd` | `sqlcmd -?` |
| JDK | 17 (`JAVA_HOME` trỏ đúng) | `java -version` |
| Android SDK | platform-tools, build-tools, NDK (cài qua Android Studio); đặt `ANDROID_HOME` | `adb version` |
| MuMu emulator | đã có | |
| ngrok | đã có | `ngrok version` |

### 6.3. Lấy code và cài thư viện

```powershell
git clone https://github.com/thinh082/DATN_NguyenPhuocThinh_1150070040.git
cd DATN_NguyenPhuocThinh_1150070040
cd Admin; npm ci; cd ..
cd Client; npm ci; cd ..
dotnet build Server
```

### 6.4. Khôi phục CSDL

```powershell
# Xem thư mục DATA và Backup của SQL Server máy mới
sqlcmd -S localhost -E -C -Q "SELECT SERVERPROPERTY('InstanceDefaultDataPath'), SERVERPROPERTY('InstanceDefaultBackupPath')"
# Chép SmartBusDb_20261211.bak vào thư mục Backup ở trên, rồi:
sqlcmd -S localhost -E -C -b -Q "RESTORE DATABASE SmartBusDb FROM DISK=N'<Backup>\SmartBusDb_20261211.bak' WITH REPLACE, MOVE N'SmartBusDb' TO N'<DATA>\SmartBusDb.mdf', MOVE N'SmartBusDb_log' TO N'<DATA>\SmartBusDb_log.ldf'"
```

Chuỗi kết nối trong `secrets.json` máy cũ là `Server=THINHPC;...;User Id=...` (SQL login của máy cũ) → **phải đổi** cho máy mới:

```powershell
dotnet user-secrets set "ConnectionStrings:DefaultConnection" "Server=localhost;Database=SmartBusDb;Trusted_Connection=True;TrustServerCertificate=True" --project Server
```

Instance khác thì đổi `localhost`, ví dụ `localhost\SQLEXPRESS`.

Nếu không có `.bak` / `secrets.json`: dựng CSDL sạch bằng 13 script theo `SETUP_MAY_MOI.md` mục 3 Cách B và thêm `09`→`13` theo thứ tự số (tất cả chạy với `-I -f i:65001`), chạy `dotnet run --project SetupKhoa`, rồi tự đặt lại `VnPay:*` (mục 6.6). Khi đó tài khoản hành khách phải xác thực định danh lại trong app.

### 6.5. Chạy Backend + Web Admin

```powershell
# Terminal 1 – Backend (giữ cổng 5056)
dotnet run --project Server --launch-profile http -- --urls "http://0.0.0.0:5056"
# Kiểm tra: http://localhost:5056/swagger

# Terminal 2 – Web Admin: http://localhost:5173
cd Admin; npm run dev
```

### 6.6. ngrok + VNPAY sandbox

- IPN URL đang đăng ký với merchant VNPAY `QLWU8WAP`: `https://celtic-rebuff-trekker.ngrok-free.dev/api/ThanhToan/vnpay-ipn`. `secrets.json` máy cũ cũng dùng domain này cho `VnPay:ReturnUrl` / `VnPay:IpnUrl`.
- Nếu máy mới đăng nhập **cùng tài khoản ngrok** có domain này:
  ```powershell
  ngrok http --url=celtic-rebuff-trekker.ngrok-free.dev 5056
  ```
  Tắt ngrok trên máy cũ trước (một domain chỉ chạy được một phiên).
- Nếu dùng **domain ngrok khác**: đổi Return/IPN rồi khởi động lại Backend, **và** sửa IPN URL trên trang quản lý merchant sandbox VNPAY (không sửa thì VNPAY không gọi IPN, đơn không chuyển sang đã thanh toán):
  ```powershell
  dotnet user-secrets set "VnPay:ReturnUrl" "https://<domain>/api/ThanhToan/vnpay-return" --project Server
  dotnet user-secrets set "VnPay:IpnUrl" "https://<domain>/api/ThanhToan/vnpay-ipn" --project Server
  ```
- Kiểm tra: mở `https://<domain>/swagger` từ điện thoại dùng 4G được là thông. Trang Return qua ngrok free hiện trang cảnh báo của ngrok trước (bấm Visit Site).
- Thẻ test: thẻ NCB thử nghiệm VNPAY cấp kèm merchant sandbox (đã dùng cho đơn 20347).

### 6.7. App di động trên MuMu

```powershell
# Kết nối adb tới MuMu (MuMu 12: cổng 16384; bản cũ: 7555). Cổng xem trong MuMu → Cài đặt → ADB nếu khác.
adb connect 127.0.0.1:16384
adb devices
# Cho app trên MuMu gọi Backend và Metro của máy tính qua localhost
adb reverse tcp:5056 tcp:5056
adb reverse tcp:8081 tcp:8081
```

Tạo `Client/.env.local` (không commit):

```
EXPO_PUBLIC_API_BASE_URL=http://localhost:5056
```

Không dùng `adb reverse` thì đặt `http://<IP LAN máy tính>:5056` và mở Windows Firewall cho cổng 5056.

Build và cài bản development (bắt buộc: soát vé dùng SQLCipher, Expo Go không chạy được):

```powershell
cd Client
npx expo run:android --device   # chọn thiết bị MuMu
```

- Lần đầu build Gradle lâu. Thư mục `android/` do Expo tự sinh, không sửa tay.
- Báo "Unable to load script": chạy lại `adb reverse tcp:8081 tcp:8081`, rồi Reload.
- Khởi động lại MuMu → chạy lại `adb connect` và 2 lệnh `adb reverse`.
- Điện thoại thật cắm USB: cũng `npx expo run:android --device`, và `adb -s <serial> reverse tcp:5056 tcp:5056` / `tcp:8081 tcp:8081`.

### 6.8. Gợi ý bố trí khi quay

- **MuMu = máy hành khách** (mua vé, VNPAY, hiện QR động, hủy vé). Thanh toán VNPAY mở trình duyệt ngoài trong MuMu.
- **Máy soát vé cần camera**: nên dùng điện thoại thật làm máy soát vé, quét QR đang hiện trên màn hình MuMu. Camera MuMu chỉ dùng được khi máy tính có webcam và đã bật trong MuMu.
- Tài khoản (mật khẩu `123456`): `thinh@smartbus.vn` (hành khách), `soatve01@smartbus.vn` (soát vé), `admin@smartbus.vn` (Web Admin). QR xe demo: `11111111-1111-1111-1111-111111111111`.
- Gói soát vé chỉ chứa vé có lúc tải → **mua vé / xác thực trước rồi mới mở phiên soát vé** (hoặc bấm cập nhật gói giữa phiên).
- Demo ngoại tuyến: tắt Wi-Fi/dữ liệu trên **máy soát vé**, không tắt mạng máy tính chạy Backend.
- Trước khi quay: đăng nhập sẵn, tắt thông báo cá nhân, không mở `secrets.json` hay chuỗi bí mật VNPAY trên màn hình.

### 6.9. Kiểm tra nhanh trước khi quay

```powershell
cd Client; npx tsc --noEmit; node --test tests/*.test.mjs   # 27/27
cd ../Admin; npm test; npm run build                         # 6/6
```
