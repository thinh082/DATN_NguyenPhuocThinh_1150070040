# Hủy vé và yêu cầu hoàn tiền — 2026-12-08

## Chính sách

- Hành khách chỉ được hủy vé của mình khi vé đang hoạt động, còn hạn sử dụng, chưa có lượt đi hợp lệ và chưa hết 15 phút kể từ lúc phát hành. Thời hạn dùng chung trong `VeService.HuyVe.cs`.
- Biểu giá có `phanTramHoan = NULL` và vé thực trả 0đ đều không đủ điều kiện. Mặc định khi chạy migration lần đầu, vé lượt và vé tháng có thực thu dương nhận 90%. Số tiền hoàn lấy từ đơn giá từng vé sau miễn giảm, bao gồm giá đã tính theo vùng, rồi nhân với tỷ lệ hoàn và làm tròn đồng. Nếu số thực trả có phần lẻ, số tiền hoàn nguyên đồng không vượt số thực trả.
- Khi xác nhận, server kiểm tra lại điều kiện trong giao dịch serializable, thu hồi vé, ghi `NhatKyThuHoiVe` và lưu yêu cầu `ChoHoanTien` cùng giao dịch. Gọi lại cho vé đã có yêu cầu nhận HTTP 409. Admin chỉ chuyển được yêu cầu đang chờ sang `DaHoanTien` hoặc `TuChoi`. Từ chối hoàn tiền vẫn giữ vé ở trạng thái thu hồi.

## Dữ liệu

- `11_huy_ve_hoan_tien.sql` thêm `GiaVe.phanTramHoan`, bảng `YeuCauHuyVe` và chỉ mục tra cứu lượt đi theo vé để giảm phạm vi dữ liệu bị khóa khi kiểm tra hủy. Script giữ nguyên tỷ lệ do admin đặt khi chạy lại.
- Một vé có tối đa một yêu cầu. Bảng lưu số tiền thực trả, tỷ lệ và số tiền hoàn tại thời điểm hủy, thông tin người nhận, trạng thái, thời gian, người xử lý, mã chuyển khoản hoặc ghi chú. STK lưu bằng AES-256-GCM và bốn số cuối. Chỉ API chi tiết dành cho quản trị viên giải mã STK của yêu cầu đang chờ, với phản hồi `Cache-Control: no-store`.

## API

| Phương thức | Đường dẫn | Nội dung |
|---|---|---|
| GET | `/api/Ve/dieu-kien-huy?maVe=` | Điều kiện, tiền thực trả, tỷ lệ và tiền hoàn, hạn hủy |
| POST | `/api/Ve/huy-ve` | Kiểm tra, thu hồi vé và tạo yêu cầu |
| GET | `/api/Ve/yeu-cau-hoan-tien-cua-toi` | Lịch sử của hành khách, STK che |
| GET | `/api/Admin/yeu-cau-hoan-tien` | Danh sách có lọc trạng thái và phân trang, STK che |
| GET | `/api/Admin/yeu-cau-hoan-tien/{id}` | Chi tiết yêu cầu, STK đầy đủ khi đang chờ |
| POST | `/api/Admin/yeu-cau-hoan-tien/{id}/da-hoan` | Xác nhận đã chuyển khoản, bắt buộc mã giao dịch |
| POST | `/api/Admin/yeu-cau-hoan-tien/{id}/tu-choi` | Từ chối, bắt buộc ghi lý do |

Ví vé trả thêm `coTheHuy`. API danh sách biểu giá và cập nhật giá nhận hoặc trả `phanTramHoan`.

## Giới hạn

Admin chuyển khoản thủ công rồi ghi mã giao dịch vào hệ thống. Chưa tích hợp API hoàn tiền của cổng thanh toán. Thiết bị soát vé đã tải gói trước khi hủy vẫn có thể chấp nhận vé khi ngoại tuyến. Khi đồng bộ, server đánh dấu `STALE_REVOCATION` theo cơ chế có sẵn.

## Kiểm chứng

- Chạy script 11 hai lần trên `SmartBusDb` bằng `sqlcmd -S localhost -d SmartBusDb -E -b -f 65001 -i Server/Database/11_huy_ve_hoan_tien.sql`.
- `dotnet build -c Release` thành công, 0 cảnh báo và 0 lỗi. `dotnet test -c Release` đạt 57/60, gồm 7/7 ca hủy và hoàn tiền. Ba lỗi cũ là hai ca cache dùng khóa cũ và một ca thanh toán giả lập chọn biểu giá 0đ.
- Client đạt `npx tsc --noEmit` và `npx expo lint`. Một cảnh báo sẵn có ở `components/StepPager.tsx`. Đã hoàn nguyên các file do Expo lint tự sinh.
- Admin đạt `npm run build` và `npm test` (6/6). Chưa thử thao tác trực tiếp trên giao diện. Server dev cổng 5056 chưa được khởi động lại.

## File thay đổi

- CSDL và model: `Server/Database/11_huy_ve_hoan_tien.sql`, `Server/Entities/GiaVe.cs`, `Server/Entities/YeuCauHuyVe.cs`, `Server/Data/SmartBusDbContext.cs`, `Server/Models/HuyVeDto.cs`, `Server/Models/VeDto.cs`.
- API và nghiệp vụ: `Server/Services/VeService.cs`, `Server/Services/VeService.HuyVe.cs`, `Server/Controllers/VeController.cs`, `Server/Controllers/AdminController.cs`, `Server/Controllers/AdminController.HoanTien.cs`.
- Giao diện: `Client/App.tsx`, `Client/HuyVeModal.tsx`, `Client/services/veService.ts`, `Admin/src/main.tsx`.
- Test và ghi chú: `Server.Tests/HuyVeHoanTienTests.cs`, `context/HUY_VE_HOAN_TIEN_2026-12-08.md`.
