# Thanh toán VNPAY sandbox – 09/12/2026

## Cấu hình
- Bảng `CauHinhCongThanhToan` (script `Server/Database/13_cau_hinh_vnpay.sql`): `maCong`='VNPAY', `maWebsite` (vnp_TmnCode), `urlThanhToan`, `urlTraVe`, `urlIpn`, `biMatMaHoa` (vnp_HashSecret mã hóa AES-256-GCM), `phienBanApi` 2.1.0, `moiTruong`, `trangThai`.
- Giá trị nạp từ user-secrets khi server khởi động (`DuLieuKhoiTao.NapCauHinhVnPayAsync`); đổi secret thì server tự cập nhật bản ghi. KHÔNG ghi secret vào SQL/git.
  ```
  dotnet user-secrets set "VnPay:TmnCode" "<ma>" --project Server
  dotnet user-secrets set "VnPay:HashSecret" "<bi mat>" --project Server
  dotnet user-secrets set "VnPay:PaymentUrl" "https://sandbox.vnpaytest.vn/paymentv2/vpcpay.html" --project Server
  dotnet user-secrets set "VnPay:ReturnUrl" "https://<ngrok>/api/ThanhToan/vnpay-return" --project Server
  dotnet user-secrets set "VnPay:IpnUrl" "https://<ngrok>/api/ThanhToan/vnpay-ipn" --project Server
  ```
- IPN URL đã đăng ký với VNPAY: `https://vindicate-contents-pull.ngrok-free.dev/api/ThanhToan/vnpay-ipn` → ngrok phải chạy `ngrok http --url=vindicate-contents-pull.ngrok-free.dev 5056`.

## API (`Server/Controllers/ThanhToanController.cs`, `Server/Services/VnPayService.cs`)
| Phương thức | Đường dẫn | Nội dung |
|---|---|---|
| POST | `/api/ThanhToan/vnpay/tao-url` (HanhKhach) | Kiểm tra đơn (chủ đơn, ChoThanhToan, còn hạn, > 0đ), tạo `ThanhToan` KhoiTao, trả URL đã ký HMAC-SHA512; `vnp_TxnRef` = `ThanhToan.maYeuCau`; hạn thanh toán ≤ 15 phút và ≤ hạn đơn |
| GET | `/api/ThanhToan/vnpay-ipn` (VNPAY gọi) | Kiểm chữ ký (97), tìm giao dịch (01), số tiền (04), đã xử lý (02), chống xử lý trùng bằng `SuKienThanhToan` (UQ congThanhToan+maSuKienCong); mã 00 → `ThanhToan` ThanhCong, `DonHang` DaThanhToan, gọi `phatHanhVe` có sẵn; mã khác → ThanhToan ThatBai, đơn giữ ChoThanhToan; trả `{"RspCode","Message"}` |
| GET | `/api/ThanhToan/vnpay-return` | Trang HTML báo kết quả cho hành khách; chỉ kiểm chữ ký, không cập nhật CSDL (IPN là nguồn sự thật) |
| GET | `/api/ThanhToan/trang-thai?donHangId=` (HanhKhach) | Trạng thái đơn + giao dịch VNPAY mới nhất, app hỏi định kỳ |

## App
- `ThanhToanMoPhongModal.tsx`: nút "Thanh toán qua VNPAY" mở URL bằng trình duyệt, hỏi trạng thái mỗi 3 giây; khi `DaThanhToan` → báo thành công, mở ví vé. Nút cũ đổi tên "Thanh toán mô phỏng".

## Kiểm thử
- `Server.Tests/VnPayTests.cs`: 8 unit (chuỗi ký, vector HMAC-SHA512 đối chiếu Python, bỏ qua tham số, sửa tham số, sai bí mật) + 6 tích hợp (tạo URL, đơn người khác, IPN thành công phát hành 1 vé và gọi lại → 02, IPN thất bại, 04/97/01, Return).
- Toàn bộ: Server 191/191, Client 27/27, Admin 6/6.
- Đã gọi thật sandbox: URL tạo ra mở được trang "Chọn phương thức thanh toán (Test)" (chữ ký hợp lệ).

## Còn lưu ý
- Trang Return đi qua ngrok bản free sẽ hiện trang cảnh báo của ngrok trước (bấm Visit Site).
- Lỗi có từ trước: thanh toán mô phỏng "Thất bại" gán `DonHang.trangThai = 'ThatBai'` nhưng `CK_DonHang_trangThai` không cho giá trị này.
