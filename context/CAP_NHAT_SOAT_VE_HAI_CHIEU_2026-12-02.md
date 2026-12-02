# Cập nhật soát vé, lộ trình hai chiều và kết nối (02/12/2026)

## Bối cảnh

Chuẩn bị demo. Khi test máy soát vé phát sinh các câu hỏi: vì sao mỗi tuyến chỉ có 1 chuyến lượt đi, vì sao thẻ miễn phí quét lại bị từ chối, hàng đợi đồng bộ báo lỗi và tắt Wi‑Fi vẫn báo trực tuyến.

## Quy tắc soát vé (không đổi, dùng để trả lời hội đồng)

- **Thẻ miễn phí**: mỗi **chuyến xe** ghi 1 lượt đi. Sang chuyến khác (kể cả chiều về cùng tuyến) quét lại được.
- **Vé lượt**: dùng 1 lần là hết.
- **Vé tháng**: không giới hạn chuyến, chỉ chặn quét lại cùng mã QR trong cùng bước TOTP 30 giây.
- Logic ở `Client/services/soatVeOffline.mjs` (trên máy) và `Server/Services/OfflineSyncService.cs`, `SoatVeService.cs` (máy chủ).

## Nguyên nhân các lỗi đã gặp

1. **Thẻ miễn phí bị `DA_SU_DUNG` dù đã sang ngày mới**: chuyến xe không tự kết thúc. Toàn bộ chuyến `DangChay` đã quá `gioKetThucDuKien`, nên mỗi phiên mới vẫn dùng lại chuyến cũ đã có lượt đi của thẻ.
2. **Sau khi bấm "Khởi tạo ngày mới" vẫn bị từ chối**: server đã đóng phiên và chuyến cũ, nhưng điện thoại vẫn giữ gói soát vé cũ (gắn với chuyến cũ). Cách xử lý: bấm **Kết thúc phiên** → **Tải danh sách thiết bị và chuyến** → chọn chuyến mới → bắt đầu phiên.
3. **Mỗi tuyến chỉ có lượt đi**: seed `05_seed_chuyen_xe_134_tuyen.sql` chỉ tạo lộ trình chiều `Di`, và nút "Khởi tạo ngày mới" nhóm theo tuyến nên chỉ tạo lại 1 chuyến/tuyến.
4. **Giờ xuất bến trên mobile lệch 7 tiếng**: API trả `DateTime` không có hậu tố `Z`, app hiểu nhầm là giờ địa phương.
5. **"1 lỗi" trong hàng đợi đồng bộ**: server trả HTTP 400 "Thời điểm quét nằm ngoài hạn gói hoặc ở tương lai" (giờ điện thoại lệch vài giây so với lúc tạo gói). Thử lại không qua được.
6. **Tắt Wi‑Fi vẫn trực tuyến**: app chỉ ping `/api/ping`. Điện thoại cắm USB với `adb reverse tcp:5056`, nên vẫn tới được backend qua cáp.

## Thay đổi

### Database

- Script mới `Server/Database/09_lo_trinh_hai_chieu.sql` (idempotent, có `SET QUOTED_IDENTIFIER ON`):
  - Chuẩn hóa tên lộ trình theo tên tuyến: `A → B` (đi) và `B → A` (về).
  - Tạo lộ trình chiều `Ve` cho mọi tuyến chưa có; sao chép trạm chiều đi theo thứ tự ngược nếu có.
  - Tạo xe riêng chiều về (biển số `51C-xxx.xx`) và 1 chuyến `DangChay` chiều về cho mỗi tuyến. Mỗi xe chỉ có 1 chuyến đang chạy để QR dán xe không xung đột.
  - Tuyến 01: thêm trạm `GBS01` "Ga metro Ba Son" làm trạm đầu lượt đi và trạm cuối lượt về. Tuyến 150: đổi trạm `TV01` thành "Bến xe Miền Đông mới".
- Đã chạy trên `SmartBusDb` local: 158 chuyến lượt đi + 158 chuyến lượt về đang chạy.
- README đã thêm lệnh chạy script 09.

### Backend

- `AdminController.KhoiTaoChuyenNgayMoi`: nhóm chuyến mẫu theo (tuyến, chiều) thay vì chỉ theo tuyến, nên "Khởi tạo ngày mới" tạo lại cả lượt đi và lượt về. Cần khởi động lại backend sau khi cập nhật.

### Mobile (`Client/`)

- `SoatVeScreen.tsx`:
  - Giờ xuất bến parse là UTC khi chuỗi không có múi giờ.
  - Hàng đợi đồng bộ hiện thời điểm và lý do của từng sự kiện lỗi, thêm nút **Bỏ qua sự kiện lỗi**.
  - Nhãn kết nối: "Trực tuyến · đã kết nối máy chủ" / "Ngoại tuyến · soát vé bằng gói đã tải", icon đám mây.
- `services/khoSoatVe.ts`: thêm `boQuaSuKienLoi` (đặt `synced=3`, không gửi lại).
- `services/ketNoi.ts`: dùng `useNetworkState()` của `expo-network`; không có Wi‑Fi/4G thì báo ngoại tuyến ngay, ngoài việc ping máy chủ.
- `package.json`: thêm `expo-network` ghim `58.0.5` (bản 58.0.6 mới phát hành dưới 7 ngày). **Cần build lại app Android** vì là module native.
- `ThanhToanMoPhongModal.tsx`: bỏ chữ "mô phỏng" trên giao diện, bỏ nút "Thanh toán thất bại", nút chính chỉ còn "Thanh toán".

## Build Android trên máy này

`JAVA_HOME` hệ thống trỏ tới `C:\Program Files\Java\jdk-17` (không tồn tại). Dùng JDK trong bộ công cụ build:

```powershell
$env:JAVA_HOME = "$env:LOCALAPPDATA\SmartBusBuildTools\jdk-17.0.21.1+2"
cd Client
npx expo run:android --device
```

Nếu Metro đang chạy sẵn, thêm `--no-bundler`, sau đó nối lại cổng:

```powershell
adb reverse tcp:8081 tcp:8081
adb reverse tcp:5056 tcp:5056
```

## Demo ngoại tuyến

- Tắt cả Wi‑Fi và 4G (hoặc bật chế độ máy bay) → app báo ngoại tuyến. Chỉ tắt Wi‑Fi mà còn 4G thì vẫn trực tuyến.
- Hoặc giữ mạng, ngắt đường tới backend: `adb reverse --remove tcp:5056`, nối lại bằng `adb reverse tcp:5056 tcp:5056`.
- Kịch bản: có mạng tải gói → ngắt kết nối → quét vé (vào "chờ gửi") → nối lại → app tự đồng bộ.
- Demo thẻ miễn phí hai chiều: quét ở chuyến lượt đi → kết thúc phiên → chọn chuyến lượt về cùng tuyến → quét lại thẻ, hợp lệ.

## Việc còn mở

- 156 tuyến chưa có danh sách trạm dừng (chỉ tuyến 01 và 150 có). Không tự tạo trạm/tọa độ giả. Demo nên dùng tuyến 01.
- Mỗi chiều mỗi ngày chỉ có 1 chuyến. Cần thêm chuyến thì dùng "Tạo chuyến" trên web admin.
- Điện thoại không được báo khi server đóng phiên/chuyến; vẫn quét tiếp bằng gói cũ cho đến khi bấm Kết thúc phiên.
- Server đồng bộ vẫn nhận lượt quét có thời điểm sau khi phiên đã kết thúc (chỉ kiểm tra hạn gói 24 giờ).
