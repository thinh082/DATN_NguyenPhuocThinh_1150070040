# Giá vé lượt theo vùng — 2026-12-08

## Thiết kế đã triển khai

- Nạp mốc từ sheet `LoTrinh` vào `MocLoTrinh` theo phiên bản mới nhất của từng chiều. Nạp biểu giá vào `MucGiaChang` theo bậc tăng dần. Chạy lại script chỉ thêm bản ghi thiếu, giữ các chỉnh sửa vùng và giá đã lưu.
- Với `M` mốc và `N` mức, mốc thứ `i` vào vùng `1 + floor((i - 1) × (N - 1) / (M - 1) + 0,5)`. Bậc giá bằng vùng xuống trừ vùng lên cộng 1. Điểm xuống phải đứng sau điểm lên. Tiền miễn giảm theo tỷ lệ của biểu giá toàn tuyến, làm tròn đến đồng.
- App mở sheet chi tiết tuyến từ danh sách mua vé hoặc khung mua nhanh sau khi quét QR xe. Mua nhanh chọn sẵn chiều chuyến. Server báo giá qua `gia-chang`, tự tính lại khi tạo đơn và lưu tên điểm cùng số vùng. Ví giữ dòng chặng đã mua.
- DB local không có đơn chặng từ bản thử. Migration hỗ trợ DB có đơn như vậy bằng cách giữ tên điểm và giá lúc mua. Số vùng để trống cho các đơn lịch sử vì thứ tự trạm ước tính cũ khác thứ tự mốc Excel. Đơn chặng ghi mới phải có số vùng.
- Nguồn mốc và giá là `word/xe_buyt_tphcm_2025.xlsx`, tổng hợp từ Vietnammoi ngày 24/05/2025. Tuyến 62-8 dùng 8.000 / 12.000 / 18.000đ, khớp thông báo TTQLGTCC TP.HCM ngày 14/11/2017.

## Đối chiếu 24 tuyến

Hai cột mốc là số mốc trong Excel. DL03 và DL04 có lộ trình vòng bắt đầu và kết thúc tại Bến xe buýt Sài Gòn, không tương ứng với hai chiều tách riêng trong DB. Hai tuyến này dùng giá toàn tuyến và không nạp mốc chọn chặng. 22 tuyến còn lại nạp đúng số mốc theo bảng.

| Tuyến | Mốc Di | Mốc Ve | Số mức áp dụng | Mức áp dụng (đ) | Ghi chú |
|---|---:|---:|---:|---|---|
| 05 | 18 | 19 | 3 | 10.000 / 20.000 / 30.000 |  |
| 60-1 | 10 | 10 | 4 | 10.000 / 20.000 / 30.000 / 45.000 |  |
| 60-2 | 4 | 4 | 5 | 15.000 / 20.000 / 25.000 / 30.000 / 40.000 | 4 mốc mỗi chiều, bỏ qua vùng 3, rút gọn tên Quốc lộ 1 |
| 60-3 | 16 | 17 | 4 | 10.000 / 20.000 / 30.000 / 45.000 |  |
| 60-5 | 18 | 16 | 2 | 20.000 / 30.000 |  |
| 60-7 | 27 | 24 | 2 | 20.000 / 40.000 |  |
| 61-05 | 15 | 15 | 3 | 15.000 / 25.000 / 35.000 | Bến xe khách Bình Dương (Excel) ↔ Thủ Dầu Một (DB) |
| 61-7 | 6 | 7 | 1 | 8.000 | Đồng giá, chỉ một mức |
| 62-1 | 9 | 8 | 3 | 10.000 / 30.000 / 35.000 |  |
| 62-2 | 12 | 11 | 4 | 8.000 / 10.000 / 18.000 / 22.000 |  |
| 62-5 | 15 | 13 | 2 | 10.000 / 15.000 |  |
| 62-6 | 9 | 9 | 2 | 15.000 / 22.000 |  |
| 62-7 | 10 | 10 | 4 | 8.000 / 10.000 / 15.000 / 22.000 |  |
| 62-8 | 11 | 10 | 3 | 8.000 / 12.000 / 18.000 |  |
| 62-9 | 9 | 12 | 3 | 10.000 / 30.000 / 40.000 |  |
| 62-10 | 14 | 13 | 3 | 15.000 / 28.000 / 42.000 |  |
| 62-11 | 4 | 4 | 3 | 10.000 / 18.000 / 32.000 |  |
| 63-1 | 24 | 23 | 4 | 12.000 / 30.000 / 40.000 / 70.000 |  |
| 70-1 | 13 | 13 | 3 | 8.000 / 15.000 / 25.000 |  |
| 70-2 | 8 | 8 | 5 | 10.000 / 15.000 / 30.000 / 35.000 / 40.000 |  |
| 70-5 | 3 | 3 | 1 | 10.000 | Đồng giá, chỉ một mức |
| 72-1 | 20 | 20 | 2 | 150.000 / 200.000 | Tên lộ trình Ve trong DB ghi chiều Di |
| DL03 | 43 | 0 | 1 | 500.000 | Đồng giá du lịch |
| DL04 | 31 | 0 | 1 | 10.000 | Đồng giá, một mức, Excel chỉ có vòng Di |

- Mức cao nhất khớp `GiaVe.giaGoc` của cả 24 tuyến. DL03 có bảy mức trong Excel (50.000 / 150.000 / 200.000 / 300.000 / 350.000 / 400.000 / 500.000đ), giữ mức đồng giá 500.000đ đang dùng. Đã bỏ 7.000đ ở 60-1, 60-3, 60-5 và 60-7.
- 61-05 dùng tên bến cụ thể trong Excel cho đầu Thủ Dầu Một. Cả hai chiều có đầu cuối đảo đúng. Các tên tương ứng khác gồm Tân Trụ ↔ Bến xe Tân (62-1), Bến xe khách Long An ↔ Bến xe Tân An (62-8), Bến xe Gò Công ↔ Thị xã Gò Công (62-9) và Bó Heo ↔ Bố Heo (70-5). Với 72-1, sheet chọn chiều hiển thị đầu cuối từ mốc Excel vì tên lộ trình Ve trong DB ghi theo chiều Di. Đã bỏ tiền tố mô tả chiều bị ghép vào mốc đầu của hai chiều 72-1.
- 60-2 có vùng 1, 2, 4, 5 theo công thức đã chốt. Hai tên mốc Quốc lộ 1 trong Excel vượt 200 ký tự nên được rút gọn ở ranh giới từ và thêm dấu ba chấm.
- 61-3, 61-8 và 61-9 thuộc diện miễn phí NQ 09. Ví dụ 61-3 chiều Ve dùng để đối chiếu công thức: mốc 1 ở vùng 1 và mốc 4 ở vùng 2 cho bậc 2 (20.000đ trong ví dụ).

## Kiểm chứng

- `sqlcmd -S localhost -d SmartBusDb -E -b -f 65001 -i Server/Database/10_gia_ve_theo_chang.sql` chạy hai lần thành công. Còn 544 mốc, 68 mức, 0 trạm mã `628_%`; `CL01` vẫn có trong danh mục. Đã kiểm tra thêm trên DB tạo mới bằng script 01–09 và chạy script 10 hai lần, cùng số lượng mốc và mức giá.
- `dotnet build -c Release` và build Debug ra `bin/Verify/` thành công, 0 cảnh báo và 0 lỗi. Build Debug mặc định vướng `Server.exe` đang chạy.
- `dotnet test -c Release` đạt 50/53, gồm toàn bộ 11 ca giá theo vùng. Ba lỗi đã biết là `VanHanhService_WithCache_CachesRouteListAndInvalidatesOnSave`, `VeService_WithCache_CachesFareList` và `ThanhToanGiaLap_SuccessFailureCancel_StateTransitionsAndIdempotency`.
- `npx tsc --noEmit` đạt. `npx expo lint` đạt với một cảnh báo hook ở `components/StepPager.tsx`. Đã hoàn nguyên package manifest, lockfile và cấu hình ESLint do lệnh lint sinh ra.
- Tiến trình dev ở cổng 5056 vẫn là tiến trình cũ. API mới đã được kiểm tra qua test tích hợp service và DB, chưa thử giao diện trực tiếp.

## File thay đổi

- CSDL: `Server/Database/10_gia_ve_theo_chang.sql`, `Server/Database/tools/sinh_moc_gia_vung.py`.
- Server: `Server/Controllers/VeController.cs`, `Server/Data/SmartBusDbContext.cs`, `Server/Entities/ChiTietDonHang.cs`, `Server/Entities/MocLoTrinh.cs`, `Server/Entities/MucGiaChang.cs`, `Server/Models/VeDto.cs`, `Server/Services/VeService.cs`. Bỏ `Server/Entities/BacGiaChang.cs` của bản thử.
- Client: `Client/App.tsx`, `Client/services/veService.ts`, đổi `Client/ChonChangModal.tsx` thành `Client/ChiTietMuaVeModal.tsx`, bỏ trường km của bản thử trong `Client/services/vanHanhService.ts`.
- Test và ghi chú: `Server.Tests/GiaVeTheoChangTests.cs`, `context/GIA_VE_THEO_CHANG_2026-12-08.md`.
