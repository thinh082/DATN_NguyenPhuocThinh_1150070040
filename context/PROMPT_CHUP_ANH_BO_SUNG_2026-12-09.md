# Giao việc: chụp bổ sung / chụp lại ảnh cho Word (09/12/2026, tối)

Repo: `E:\Project\DATN_NguyenPhuocThinh_1150070040`, nhánh `main`. Ảnh lưu vào `word/screenshots/`.
Không sửa code, không sửa Word, không commit/push. Không tắt/khởi động lại Backend (cổng 5056) và ngrok.

## Môi trường
- Backend: `http://localhost:5056`. Web Admin: `http://localhost:5173` (nếu tắt: `cd Admin && npm run dev`).
- Tài khoản (mật khẩu `123456`): `admin@smartbus.vn`, `soatve01@smartbus.vn`, `thinh@smartbus.vn`.
- Web Admin: chụp cửa sổ trình duyệt cùng kích thước các ảnh cũ (1279x1003), có thanh menu trái, không có DevTools/thanh bookmark.
- App: cùng thiết bị/cách chụp như các ảnh App_xx, Soat_xx đã có.

## Lỗi chung của ảnh cũ cần tránh
Bảng có thanh cuộn ngang đang bị cuộn sang phải → **mất cột đầu** (Admin_08, Admin_10, Admin_11). Trước khi chụp phải cuộn bảng về **sát trái** (thấy cột đầu tiên đầy đủ). Nếu bảng vẫn bị cắt cột Thao tác, thu nhỏ trang (Ctrl + -, 90%) thay vì cuộn.

## A. Chụp lại (ghi đè đúng tên file)
| # | File | Yêu cầu |
|---|---|---|
| 1 | `Admin_08_BieuGia_PhanTramHoan.png` | Trang Biểu giá, bảng cuộn sát trái (thấy cột Loại vé/Nhóm), có cả dòng "Không cho hủy" và dòng "90%". |
| 2 | `Admin_10_ThietBiSoatVe.png` | Trang Thiết bị soát vé, bảng cuộn sát trái (thấy đủ **Tên thiết bị**). |
| 3 | `Admin_11_Ve_MoKhoa.png` | Trang Vé điện tử, bảng cuộn sát trái, **phải có ít nhất 1 vé trạng thái "Tạm khóa" với nút "Mở khóa"** cùng các vé "Hoạt động" có nút "Tạm khóa". Cách tạo: bấm "Tạm khóa" trên 1 vé lượt Hoạt động của Nguyễn Phước Thịnh, lý do "Kiểm tra đối soát" (hoặc dùng vé đã bị tạm khóa ở mục C.1). KHÔNG mở khóa trước khi chụp xong ảnh 4. |
| 4 | `Admin_12_ChuyenXe_KhoiTaoNgayMoi.png` (file mới, giữ nguyên ảnh cũ) | Trang Chuyến xe → bấm **"Khởi tạo ngày mới"** → chụp khi còn thấy thông báo kết quả (toast) và danh sách có chuyến của **ngày 9/12/2026**. Ảnh cũ toàn chuyến 3/12 "Đang chạy" nên không dùng. Nếu toast biến mất quá nhanh, chụp danh sách sau khi tạo và ghi lại nội dung toast. |

## B. Chụp mới
| # | File | Yêu cầu |
|---|---|---|
| 5 | `Admin_14_LoTrinh_HaiChieu.png` | Trang **Lộ trình & Trạm**: gõ ô tìm kiếm một mã tuyến (ưu tiên `01` hoặc `62-8`) để thấy **2 dòng cùng tuyến: Chiều Đi và Chiều Về**, có cột **Phiên bản**. |
| 6 | `Admin_15_LoTrinh_ChiTiet.png` | Mở chi tiết 1 lộ trình ở ảnh 5: thấy "Chiều: …", "Phiên bản: v…" và danh sách trạm/mốc. |
| 7 | `Admin_16_ThietBi_Form.png` | Trang Thiết bị soát vé → bấm **Sửa** một thiết bị → chụp form (tên thiết bị, trạng thái). Bấm Hủy/Đóng, không lưu. |
| 8 | `Admin_17_DonHang_VNPAY.png` | Trang **Đơn hàng**: tìm thấy đơn **20347** (Đã thanh toán, VNPAY) và **20348** (Chờ thanh toán) của Nguyễn Phước Thịnh, bảng cuộn sát trái. Nếu bảng không có cột cổng thanh toán thì vẫn chụp, ghi chú lại. |
| 9 | `Soat_07_TamKhoaVe_LyDo.png` | App soát vé (`soatve01`) → phiên đang mở → Tra cứu khẩn cấp CCCD `079000000003` → bấm **"Tạm khóa vé"** trên 1 **vé lượt** (không chọn thẻ miễn phí) → chụp **modal nhập lý do** đã gõ "Nghi vấn dùng chung vé". Nếu bấm xác nhận thì vé đó dùng luôn cho ảnh 3. |
| 10 | `App_15_ThanhToan_VNPAY.png` | App hành khách (`thinh`) → mua 1 vé lượt tuyến tính phí (ví dụ tuyến 05) → modal thanh toán: chụp khi thấy nút **"Thanh toán qua VNPAY"** và nút "Thanh toán mô phỏng". Giữ modal để làm tiếp mục D. Nếu app trên máy chưa phải bản mới có nút VNPAY thì ghi lại và báo, không tự build lại. |

Ảnh native dialog của trình duyệt (`window.prompt`/`window.confirm`) có thể không chụp được bằng công cụ tự động; khi đó bỏ qua dialog, chỉ chụp trạng thái trước/sau.

## D. Luồng thanh toán VNPAY sandbox (làm tiếp từ ảnh 10, trên cùng máy ảo)
Điều kiện: ngrok đang chạy `https://celtic-rebuff-trekker.ngrok-free.dev` → `localhost:5056` (kiểm tra `http://127.0.0.1:4040`). Nếu ngrok không chạy thì dừng mục D và báo.
Thẻ test NCB của VNPAY sandbox: số thẻ `9704198526191432198`, tên `NGUYEN VAN A`, ngày phát hành `07/15`, OTP `123456`.

| # | File | Yêu cầu |
|---|---|---|
| 11 | `VNPAY_01_ChonPhuongThuc.png` | Trong modal bấm **"Thanh toán qua VNPAY"** → trình duyệt trên máy ảo mở trang "Chọn phương thức thanh toán (Test)" → chụp. |
| 12 | `VNPAY_02_NhapThe.png` | Chọn "Thẻ nội địa và tài khoản ngân hàng" → NCB → nhập thông tin thẻ test ở trên → chụp khi đã điền, trước khi bấm Tiếp tục. |
| 13 | `VNPAY_03_ThanhCong.png` | Tiếp tục → nhập OTP `123456` → thanh toán. Nếu hiện trang cảnh báo của ngrok thì bấm **Visit Site** → chụp trang SmartBus "Thanh toán thành công" (có mã giao dịch VNPAY). |
| 14 | `App_16_VNPAY_DaThanhToan.png` | Quay lại app SmartBus (nút Back/đa nhiệm): trong vòng vài giây app báo thanh toán thành công và mở ví vé → chụp màn hình thông báo hoặc ví vé có vé mới. |

Ghi lại mã đơn hàng và mã giao dịch VNPAY của lần thanh toán này. Không thử thêm ca hủy giao dịch (đã kiểm thử ở đơn 20348).

## C. Dọn dữ liệu sau khi chụp
1. Mở khóa lại vé đã tạm khóa ở ảnh 3/9 (nút "Mở khóa", lý do "Đã đối soát") **sau khi** chụp xong ảnh 3.
2. Không hủy vé, không duyệt/từ chối yêu cầu hoàn tiền #27, #30, không khóa tài khoản nào.

## Báo lại
Danh sách file (đường dẫn, kích thước), ảnh nào đạt/không đạt và lý do, mã vé đã tạm khóa/mở khóa, nội dung toast "Khởi tạo ngày mới".
