# Ghi chú demo bảo vệ (xem riêng, không chiếu)

Số mục khớp với số bước trong tour "0. Demo bảo vệ".

## 1. Xác thực định danh

**Nói:** Hệ thống kiểm tra phương thức và minh chứng, rồi ghi kết quả vào bảng NguoiDung.  
**Chỉ vào:** `phuongThucXacThuc`, `ngayXacThuc`  
**Nếu bị hỏi:** VNeID, ngân hàng, ví điện tử đang mô phỏng. CCCD chỉ kiểm có số và có ảnh.

## 2. Cấp thẻ miễn phí

**Nói:** Chỉ người đã xác thực được cấp, mỗi người một thẻ còn hạn.  
**Chỉ vào:** `phuongThucXacThuc`, `sp_getapplock`, `daCoThe`  
**Nếu bị hỏi:** Khóa theo người dùng để hai yêu cầu cùng lúc không tạo hai thẻ.

## 3. Phát hành và ký vé

**Nói:** Đóng gói nội dung vé thành JSON, ký số, sinh bí mật TOTP rồi lưu bảng Ve.  
**Chỉ vào:** `thongTinKy`, `KySoDuLieu`, `biMatTotpMaHoa`  
**Nếu bị hỏi:** `khoaKySoId` cho biết vé ký bằng khóa nào, để còn đổi khóa được.

## 4. Ký số ECDSA P-256

**Nói:** Máy chủ ký bằng khóa riêng, máy soát kiểm bằng khóa công khai.  
**Chỉ vào:** `SignData`, `SHA256`  
**Nếu bị hỏi:** Dùng ECDSA vì chữ ký chỉ 64 byte, QR gọn. Một cặp khóa ký cho mọi vé, khác nhau là nội dung.

## 5. Bí mật TOTP riêng cho từng vé

**Nói:** Mỗi vé một bí mật, sinh bằng HKDF-SHA256.  
**Chỉ vào:** `salt`, `info`, `HKDF.DeriveKey`  
**Nếu bị hỏi:** Muối không lưu lại, nên bí mật được mã hóa AES rồi lưu.

## 6. Máy chủ gửi vé về app

**Nói:** Giải mã bí mật TOTP và gửi cùng chữ ký cho ví của chủ vé.  
**Chỉ vào:** `GiaiMaAes`, `chuKyBase64`  
**Nếu bị hỏi:** Gửi bí mật xuống máy để tạo QR khi mất mạng. Máy bị root thì có rủi ro.

## 7. Tạo mã QR

**Nói:** Điện thoại tự tính mã 8 số mỗi 30 giây rồi ghép chuỗi QR, không cần mạng.  
**Chỉ vào:** `period: 30`, `digits: 8`, `SMARTBUS:v1:`  
**Nếu bị hỏi:** QR không mã hóa. Chữ ký chống vé giả, mã 30 giây chống ảnh chụp.

## 8. Tải gói kiểm tra

**Nói:** Khi có mạng, máy soát tải trước dữ liệu vé của tuyến.  
**Chỉ vào:** `duLieuDaKy`, `khoaCongKhai`, `biMatTotp`, `AddHours(24)`  
**Nếu bị hỏi:** Gói hết hạn sau 24 giờ. Gói có bí mật TOTP nên kho trên máy phải mã hóa.

## 9. Quét và lưu trên máy

**Nói:** Mỗi lượt quét đều được kiểm ngay trên máy và lưu vào kho SQLCipher.  
**Chỉ vào:** `xacThucNgoaiTuyen`, `INSERT INTO events`  
**Nếu bị hỏi:** Có mạng hay không đều đi qua hàm này.

## 10. Kiểm tra vé 5 lớp

**Nói:** Định dạng, thông tin vé, chữ ký, mã thời gian, đã dùng chưa.  
**Chỉ vào:** `p256.verify`, `current - 1, current + 1`, `DA_SU_DUNG`  
**Nếu bị hỏi:** Cho lệch một bước 30 giây để bù đồng hồ hai máy.

## 11. Đồng bộ khi có mạng

**Nói:** Gửi từng lượt quét chưa đồng bộ lên máy chủ.  
**Chỉ vào:** `synced=0`, `synced=1`, `synced=2`  
**Nếu bị hỏi:** Lỗi 400 hoặc 409 thì đánh dấu lỗi để không kẹt hàng đợi.

## 12. Máy chủ kiểm lại và cảnh báo

**Nói:** Máy chủ không tin máy soát: kiểm lại QR, chống gửi lặp, phát hiện quét trùng.  
**Chỉ vào:** `digest`, `verifier.Check`, `duplicate`, `CanhBaoGianLans`  
**Nếu bị hỏi:** Hai máy cùng mất mạng có thể cùng cho qua một vé. Trùng được phát hiện khi đồng bộ, hệ thống cảnh báo chứ chưa tự khóa vé.
