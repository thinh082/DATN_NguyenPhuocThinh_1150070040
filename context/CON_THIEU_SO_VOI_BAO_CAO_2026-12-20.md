# Code còn thiếu / lệch so với báo cáo DATN (rà ngày 20/12/2026)

Nguồn đối chiếu:
- Báo cáo Word: `Downloads\NguyenPhuocThinh_1150070040_NopBai_DATN\NguyenPhuocThinh_1150070040_BaoCaoDATN.docx`
- Báo cáo PDF (trùng MD5 với `word/NopBai_DATN_1150070040/NguyenPhuocThinh_1150070040_BaoCaoDATN.pdf`): mục 2.1 (tr. 30–31), UC01–UC10 (tr. 32–40), Kết luận (tr. 109–110)
- Code: `Server/`, `Admin/src/main.tsx`, `Client/`

## 1. GẤP – Báo cáo ghi đã làm nhưng code sai (ĐÃ SỬA 20/12)

| # | Vấn đề | Báo cáo ghi | Code hiện tại | Cách sửa |
|---|---|---|---|---|
| 1.1 | Thanh toán mô phỏng "Thất bại" lỗi 500 | Giao dịch thất bại, đơn giữ "Chờ thanh toán" (UC04, sơ đồ hoạt động/tuần tự) | `Server/Services/VeService.cs` dòng 510: `donHang.trangThai = "ThatBai";` vi phạm `CK_DonHang_trangThai` (chỉ cho `ChoThanhToan, DaThanhToan, MienPhi, Huy, HetHan`) | Bỏ dòng gán trạng thái đơn, chỉ lưu `ThanhToan.trangThai = "ThatBai"`; thêm test trong `Server.Tests/MockPaymentAndOrderTests.cs` (hiện chưa có test nhánh này) |
| 1.2 | Thất bại xong không thanh toán lại được | App/báo cáo: "Bạn có thể thử lại" | `thanhToanGiaLap` `.Include(x => x.ThanhToan)` (EF quan hệ 1-1) → thêm giao dịch mới báo lỗi "association severed" | Bỏ `.Include(x => x.ThanhToan)` (không dùng tới) |

Đã sửa cả 1.1 và 1.2; test `ThanhToanGiaLap_Failure_KeepsOrderPendingAndAllowsRetry` đạt. Toàn bộ Server.Tests: 190/192 đạt, 2 test `EmergencyLookupAndInspectionTests` fail sẵn từ trước do DB chưa có phiên soát vé đang mở (thiếu dữ liệu, không phải lỗi code).

**Báo cáo đã chốt → không sửa báo cáo, không làm thêm mục 3 (báo cáo ghi là chưa làm).**

## 2. Sửa chữ trong báo cáo (Word rồi xuất lại PDF)

| # | Vị trí | Hiện tại | Sửa thành |
|---|---|---|---|
| 2.1 | Mục 2.1 – yêu cầu Quản trị viên (tr. 31) | "thống kê lượt đi/trợ giá và xuất Excel" | **ĐÃ SỬA CODE (20/12):** thêm `GET /api/Admin/xuat-excel/{loai}` (.xlsx, `Server/Commons/XlsxWriter.cs`) + nút "Xuất Excel" trên Web Admin, giữ nguyên xuất CSV |
| 2.2 | Bảng 3.3 (tr. 88) | "Nhận đúng xe, tuyế." | "Nhận đúng xe, tuyến." |

## 3. Báo cáo đã ghi "chưa làm / hướng phát triển" – code đúng là chưa có (nên bổ sung nếu kịp)

| # | Chức năng | Code hiện tại | Việc cần làm | Sau khi làm phải sửa báo cáo |
|---|---|---|---|---|
| 3.1 | Tự động tạm khóa vé khi phát hiện gian lận | `SoatVeService.cs`, `OfflineSyncService.cs` chỉ từ chối lượt quét + tạo `CanhBaoGianLan`, không đổi trạng thái vé; `TamKhoa` chỉ gán trong `VeService.khoaVe()` (thủ công) | Khi tạo cảnh báo `QUET_TRUNG` / `DONG_BO_TRUNG_VE_LUOT`: chuyển `Ve.trangThai = "TamKhoa"`, ghi `NhatKyThuHoiVe` (lý do tự động); admin mở khóa bằng `POST /api/Admin/ve/{maVe}/mo-khoa` đã có; thêm test | Bỏ khỏi "Hướng phát triển" (tr. 109), bổ sung UC07/mục 3.2, slide 17 |
| 3.2 | Ghi nhật ký riêng từng lần tra cứu khẩn cấp CCCD/SĐT | `POST /api/SoatVe/tra-cuu-khan-cap` không ghi log | Thêm bảng nhật ký tra cứu (người tra, thiết bị, thời điểm, giá trị băm CCCD/SĐT, kết quả) + màn hình xem trên Web Admin; thêm test | CSDL thành 35 bảng (sửa mục 2.4, ERD nhóm "Soát vé và đồng bộ", slide 15), bỏ khỏi "Hạn chế" (tr. 110) |
| 3.3 | Báo cáo lượt đi theo Điều 3, Điều 4 và tuyến tính phí (quyết toán) | `BaoCaoService` chỉ thống kê theo tuyến và theo nhóm đối tượng | Thêm API gom lượt đi theo chính sách `NQ09_DIEU3` / `NQ09_DIEU4` / tính phí theo khoảng ngày + bảng trên Web Admin (có xuất CSV) | Bỏ khỏi "Hạn chế" (tr. 110), bổ sung mục 3.2 + hình |
| 3.4 | Xuất CSV theo bộ lọc | `XuatCsv` luôn lấy 1000 dòng mới nhất, không nhận khoảng ngày; Admin gọi không kèm bộ lọc | Thêm tham số `tuNgay`, `denNgay` cho API, Admin truyền khoảng ngày đang chọn | Bỏ "đồng bộ bộ lọc xuất báo cáo CSV" khỏi "Hướng phát triển" |

## 4. Không tự làm được (giữ nguyên ở "Hạn chế")

- VNeID mức 2, đọc CCCD chip NFC (đang mô phỏng).
- VNPAY môi trường thật, đối soát giao dịch, API hoàn tiền tự động.
- Ranh giới vùng giá chính thức, lộ trình chi tiết thành trạm dừng (thiếu dữ liệu nguồn).
- Đo chịu tải, triển khai cloud.

## 5. Đã kiểm tra – code có đủ như báo cáo

Đăng ký/đăng nhập/phân quyền, hồ sơ ưu tiên + minh chứng + duyệt, xác thực định danh cấp thẻ miễn phí, tra cứu tuyến/lộ trình/biểu giá, quét QR dán xe, vé lượt + vé tháng, VNPAY sandbox (tạo URL, IPN, return, trạng thái), giá chặng theo vùng, hủy vé 15 phút + hoàn tiền (STK mã hóa AES-256-GCM, hiện 4 số cuối), ví QR động, lịch sử lượt đi, chặn chụp màn hình (`expo-screen-capture`), soát vé: chọn thiết bị/chuyến, phiên, gói kiểm tra SQLCipher, xác thực ngoại tuyến, tra cứu khẩn cấp, xác nhận thủ công, khóa vé nghi vấn, đồng bộ lô; Web Admin: tuyến, lộ trình hai chiều, trạm, phương tiện, thiết bị, chuyến (khởi tạo ngày mới), biểu giá + % hoàn, nhóm đối tượng, tài khoản (khóa/mở), vé (mở khóa), nhật ký, cảnh báo, hoàn tiền, thống kê, xuất CSV.

## Thứ tự đề xuất

1. Mục 1.1 (lỗi 500) + mục 2 (sửa chữ báo cáo) – bắt buộc.
2. Mục 3.1 và 3.4 – nhỏ, ít ảnh hưởng báo cáo.
3. Mục 3.3, rồi 3.2 (đổi số bảng CSDL nên sửa nhiều chỗ nhất).

## 6. Bổ sung ngày 20/12 (báo cáo đã chốt, chỉ sửa code/dữ liệu)

- Danh mục địa chỉ: trước chỉ có 168 phường/xã TP.HCM (33 tỉnh còn lại ô phường/xã bị khóa "Chưa có dữ liệu cho tỉnh này", vẫn lưu được). Đã thêm `Server/Database/14_phuong_xa_toan_quoc.sql` (sinh bằng `tools/sinh_phuong_xa_toan_quoc.py` từ `tools/data/DM_TinhCuTru_2.json`, `DM_XaCuTru_2.json`): 34 tỉnh/thành, 3.319 phường/xã. Bỏ 2 bản ghi lỗi nguồn ("Phượng Hiệp Hòa" mã 99999, "Xã Thăng Phú" thiếu mã), sửa "Phương Thủy Xuân" → "Phường Thủy Xuân". Sửa tên "Tỉnh Quảng Ninh", "Tỉnh Bắc Ninh" (trước ghi nhầm là thành phố trung ương) trong cả script 06.
- Báo cáo tr. 86 vẫn ghi "168 phường/xã của TP.HCM" (dữ liệu code nay nhiều hơn, không ảnh hưởng chức năng).
- Test: `XuatExcel_ReturnsValidXlsxWithHeaderRow`, `EveryProvinceHasWardsAndWardsBelongToProvince`. Server.Tests 192/194 (2 test tra cứu khẩn cấp cần phiên soát vé đang mở trong DB).
