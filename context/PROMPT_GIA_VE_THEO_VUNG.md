# Giao việc: Giá vé lượt theo vùng (chặng) cho tuyến tính phí

Repo: `E:\Project\DATN_NguyenPhuocThinh_1150070040`, nhánh `main`. Người dùng đã chốt thiết kế bên dưới. Không commit, không push.

## Bối cảnh
- Hội đồng góp ý: 24 tuyến tính phí đang áp giá cao nhất toàn tuyến vì chưa tính giá theo chặng.
- Đã có bản thử (CHƯA commit, đã chạy trên DB local) tính theo tỷ lệ km, chỉ cho tuyến 62-8. Bản này phải SỬA LẠI theo thiết kế vùng:
  - `Server/Database/10_gia_ve_theo_chang.sql` (bảng `BacGiaChang`, cột chặng trong `ChiTietDonHang`, 5 trạm ƯỚC TÍNH `CL01, 628_AL, 628_BC, 628_BL, 628_LA` gắn vào `LoTrinhTramDung` của lộ trình 62-8 id 2017 (Di) và 2329 (Ve)).
  - `Server/Entities/BacGiaChang.cs`, `Server/Entities/ChiTietDonHang.cs`, `Server/Data/SmartBusDbContext.cs`, `Server/Models/VeDto.cs` (`TaoDonHangDto`, `GiaChangDto`, `BieuGiaListItemDto.coGiaChang/giaChangThapNhat`), `Server/Services/VeService.cs` (`tinhGiaChang`, `taoDonHang`, `cungChang`, `layDanhSachBieuGia`, `layDanhSachVeNguoiDung`), `Server/Controllers/VeController.cs` (`GET gia-chang`).
  - `Client/ChonChangModal.tsx`, `Client/App.tsx`, `Client/services/veService.ts`, `Client/services/vanHanhService.ts`.
  - `Server.Tests/GiaVeTheoChangTests.cs`.
  - Ghi chú: `context/GIA_VE_THEO_CHANG_2026-12-08.md`.

## Nguồn dữ liệu: `word/xe_buyt_tphcm_2025.xlsx` (đọc bằng openpyxl, đã cài)
- Sheet `Tuyen`: `maTuyen, cuLyKm, giaVeLuot, ghiChu, loaiTuyen, nguonUrl...`. Cột `ghiChu` chứa "Giá vé lượt nhiều mức: Vé lượt không trợ giá: 15,000 VNĐ; ...". Nguồn gốc: bài vietnammoi.vn 24/05/2025 "Lịch trình các tuyến xe buýt TPHCM mới nhất 2025" (https://vietnammoi.vn/lich-trinh-cac-tuyen-xe-buyt-tphcm-moi-nhat-2025-thoi-gian-gia-ve-lo-trinh-chi-tiet-202552415731119.htm).
- Sheet `LoTrinh`: `maTuyen, chieu (Di/Ve), thuTu, tenDiem` = các mốc (tên bến/đường/địa danh) theo thứ tự.
- 24 tuyến tính phí trong DB (không thuộc chính sách miễn phí NQ 09): 05, 60-1, 60-2, 60-3, 60-5, 60-7, 61-05, 61-7, 62-1, 62-2, 62-5, 62-6, 62-7, 62-8, 62-9, 62-10, 62-11, 63-1, 70-1, 70-2, 70-5, 72-1, DL03 (+ kiểm tra lại bằng DB). 61-3/61-8/61-9 là tuyến MIỄN PHÍ (NQ09 Điều 4), không đưa vào.

## Thiết kế đã chốt
1. Mỗi tuyến tính phí có N mức giá vé lượt (lọc từ `ghiChu`): chỉ lấy "Vé lượt không trợ giá", bỏ HSSV / trợ giá / vé miễn, bỏ trùng, xếp tăng dần.
   - BỎ mức 7.000đ ở 60-1, 60-3, 60-5, 60-7 (ghi lạc cuối danh sách, có thể là giá đối tượng riêng).
   - DL03 (xe 2 tầng du lịch) giữ đồng giá, không tính vùng.
   - 62-8: mức 8.000/12.000/18.000 (khớp thông báo Trung tâm QLGTCC TP.HCM 14/11/2017).
   - Mức cao nhất phải bằng `GiaVe.giaGoc` vé lượt hiện có của tuyến; nếu lệch thì KHÔNG tự sửa GiaVe, liệt kê lại.
   - Tuyến chỉ 1 mức (61-7, 70-5) hoặc không có mốc: giữ đồng giá như cũ.
2. Hành khách chọn điểm lên và điểm xuống trên danh sách mốc của một chiều.
3. Chia mốc thành N vùng theo số thứ tự (người dùng chấp nhận quy ước này, không dùng km):
   `vung_i = 1 + floor((i - 1) * (N - 1) / (M - 1) + 0.5)` với M = số mốc của chiều đó (mốc đầu vùng 1, mốc cuối vùng N). Lưu `vung` vào DB để admin chỉnh tay sau.
4. Giá = mức thứ `(vung xuống − vung lên + 1)`; cùng 1 vùng = mức thấp nhất (giá mặc định). Trạm xuống phải sau trạm lên.
   Kiểm chứng: tuyến 61-3 chiều Ve 9 mốc, 3 mức 15/20/25k: Thủ Dầu Một (mốc 1, vùng 1) → Đường Nguyễn Văn Tiết (mốc 4, vùng 2) = 20.000đ.
5. Miễn giảm giữ như bản thử: giá chặng × (soTienMienGiam / giaGoc) của biểu giá toàn tuyến, làm tròn đồng.

## Việc cần làm
### CSDL – viết lại `Server/Database/10_gia_ve_theo_chang.sql` (idempotent, chạy được trên DB đã có bản thử và DB mới)
- Bảng `MocLoTrinh(id, loTrinhId FK LoTrinh, thuTu, tenDiem nvarchar(200), vung tinyint)`, UNIQUE (loTrinhId, thuTu), CHECK thuTu > 0 AND vung >= 1. Mốc KHÔNG đưa vào `TramDung` (không có tọa độ thật).
- Bảng mức giá `MucGiaChang(id, tuyenXeId FK, bac tinyint, giaGoc, canCuChinhSach)`, UNIQUE (tuyenXeId, bac), CHECK giaGoc > 0, bac >= 1. Thay cho `BacGiaChang` (drop nếu tồn tại).
- `ChiTietDonHang`: giữ `loTrinhId, tuThuTu, denThuTu, tenTramLen, tenTramXuong`; thay `soKmChang` bằng `soVungDiQua tinyint` (drop cột/constraint cũ nếu có); cập nhật `CK_ChiTietDonHang_chang`. tuThuTu/denThuTu là `MocLoTrinh.thuTu`.
- Gỡ dữ liệu ước tính của bản thử: xóa `LoTrinhTramDung` của lộ trình 62-8 gắn với các trạm `628_%` và CL01 do script cũ thêm, xóa `TramDung` mã `628_%` (CL01 có từ trước, giữ). Kiểm tra không còn tham chiếu trước khi xóa.
- Dữ liệu: sinh INSERT mốc + mức giá từ Excel bằng script Python (để trong repo, ví dụ `Server/Database/tools/sinh_moc_gia_vung.py`), output nằm trong script 10. Map `maTuyen` → `TuyenXe.id`, chiều → `LoTrinh` phienBan mới nhất cùng chiều. Đối chiếu mốc đầu/cuối với `LoTrinh.tenLoTrinh` để chắc đúng chiều; chiều nào lệch thì báo lại.
- canCuChinhSach: ghi nguồn vietnammoi.vn 24/05/2025 + "vùng chia đều theo số mốc (quy ước)"; riêng 62-8 ghi thông báo TTQLGTCC 14/11/2017.
- Chạy script trên DB local: `sqlcmd -S localhost -d SmartBusDb -E -b -f 65001 -i <file>` (chạy 2 lần để chứng minh idempotent).

### Server
- Entity/DbContext cho `MocLoTrinh`, `MucGiaChang`; bỏ `BacGiaChang`.
- `tinhGiaChang` theo vùng; `GiaChangDto` thay `soKmChang/tongKmLoTrinh` bằng `vungLen, vungXuong, soVungDiQua, soMucGia`.
- API mới lấy mốc của tuyến cho app, ví dụ `GET /api/Ve/moc-chang?tuyenXeId=` → danh sách lộ trình còn hiệu lực (id, chieu, tenLoTrinh, moc[{thuTu, tenDiem, vung}]) + danh sách mức giá.
- `danh-sach-bieu-gia`: `coGiaChang` = vé lượt và tuyến có >= 2 mức giá và có mốc; `giaChangThapNhat` = mức 1.
- `taoDonHang`: giữ cơ chế hiện có (máy chủ tự tính lại giá, lưu chặng, chống lặp maYeuCau so cả chặng).
- KHÔNG đụng: `phatHanhVe`, bảng `Ve`, dữ liệu ký ECDSA, QR/TOTP, gói soát vé, `SoatVe*`, offline sync.

### App hành khách (Expo SDK 58 – đọc `Client/AGENTS.md`)
- Danh sách "Mua vé tuyến tính phí": nút "Mua vé" đổi thành **"Chọn tuyến"** cho mọi tuyến tính phí. Bấm → màn/sheet **chi tiết tuyến**: mã + tên tuyến, cự ly, giờ hoạt động, các mức giá; chọn chiều; nếu `coGiaChang` thì chọn điểm lên, điểm xuống trên danh sách mốc (mốc xuống chỉ hiện mốc sau mốc lên), hiện vùng + giá tạm tính (gọi `gia-chang`); nút **"Mua vé"** → `taoDonHang` → `ThanhToanMoPhongModal` như cũ. Tuyến không có giá vùng: hiện giá toàn tuyến và nút "Mua vé" luôn.
- Khung mua nhanh sau khi quét QR xe: dùng cùng màn chi tiết tuyến, chọn sẵn chiều của chuyến.
- Thay/đổi tên `ChonChangModal.tsx` cho hợp; giữ style giống `ThanhToanMoPhongModal.tsx`.
- Ví vé: giữ dòng "Chặng: A → B".

### Kiểm thử
- Sửa `Server.Tests/GiaVeTheoChangTests.cs` theo vùng: công thức vùng (mốc đầu=1, cuối=N), giá đúng mức (cùng vùng = mức 1, suốt tuyến = mức N, ví dụ với 62-8 và một tuyến 5 mức như 60-2 hoặc 70-2), từ chối mốc xuống trước mốc lên / mốc không thuộc lộ trình / lộ trình tuyến khác, tạo đơn lưu chặng + `soVungDiQua`, chống lặp theo chặng.
- `cd Server && dotnet build`; `cd Server.Tests && dotnet test`. Đã biết 3 test lỗi có từ trước, không liên quan: `CacheAndFallbackTests.VanHanhService_WithCache_CachesRouteListAndInvalidatesOnSave`, `CacheAndFallbackTests.VeService_WithCache_CachesFareList` (key cache cũ), `MockPaymentAndOrderTests.ThanhToanGiaLap_SuccessFailureCancel_StateTransitionsAndIdempotency` (chọn biểu giá 0đ).
- `cd Client && npx tsc --noEmit`. Lưu ý: `npx expo lint` tự cài eslint và sửa `package.json`, `package-lock.json`, tạo `eslint.config.js`; nếu chạy thì phải hoàn nguyên các thay đổi đó.
- Server dev của người dùng đang chạy ở http://localhost:5056; hỏi người dùng trước khi khởi động lại.

## Không được làm
- Không sửa file Word/PDF/drawio/ảnh sơ đồ. Không revert các thay đổi chưa commit khác trong repo.
- Không commit, không push.

## Báo lại
- Danh sách file đã sửa; bảng 24 tuyến: số mốc Di/Ve, số mức giá, các mức, tuyến nào giữ đồng giá và vì sao, tuyến nào lệch giá cao nhất với GiaVe hoặc lệch chiều.
- Kết quả build/test/tsc. Cập nhật `context/GIA_VE_THEO_CHANG_2026-12-08.md` theo thiết kế mới.
