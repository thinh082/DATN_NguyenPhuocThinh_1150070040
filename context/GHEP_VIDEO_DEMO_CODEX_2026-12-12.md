# Giao việc cho Codex CLI: ghép video demo SmartBus + phụ đề (12/12/2026)

Đọc toàn bộ file này rồi làm theo. Dùng ffmpeg (đã cài, `ffmpeg -version` = 9.1). Làm việc trong thư mục tạm, **không sửa, không xóa** file gốc trong `C:\Users\nguye\Videos\Screen Recordings` và thư mục `Clone\` (bản sao lưu).

## 1. Đầu vào

Thư mục: `C:\Users\nguye\Videos\Screen Recordings`

- Tất cả video quay màn hình 2558 x ~1372–1386, 30 fps, có track âm thanh AAC nhưng **im lặng hoàn toàn** (mean −91 dB) → bỏ âm thanh gốc.
- Âm thanh mở đầu là file **`âm thanh mở đầu.aac`** (16,87 s, có giọng nói). Không phải mp3.

## 2. Thứ tự ghép (bắt buộc)

| # | File | Thời lượng gốc | Xử lý riêng |
| --- | --- | --- | --- |
| 00 | `Video Mở đầu.mp4` | 20,13 s | **Cắt bỏ 3 giây cuối** (giữ 0 → 17,13 s; hình là trang bìa Word, đứng yên). Thay âm thanh bằng `âm thanh mở đầu.aac` bắt đầu tại 0 s; phần còn lại sau khi hết tiếng để im lặng |
| 01 | `Đăng ký - Đăng nhập.mp4` | 57,33 s | |
| 02 | `Cập nhật thông tin.mp4` | 36,17 s | |
| 03 | `Tra Cứu Tuyến Xe.mp4` | 36,70 s | |
| 04 | `Đặt vé - Thanh Toán thất bại.mp4` | 42,47 s | |
| 05 | `Đặt vé - thanh toán thành công.mp4` | 50,80 s | **Che thông tin bí mật (mục 3)** |
| 06 | `Yêu cầu hoàn tiền.mp4` | 36,27 s | **Che thông tin bí mật (mục 3)** |
| 07 | `Đặt vé - miễn phí.mp4` | 10,87 s | **Che thông tin bí mật (mục 3)** |
| 08 | `Quét vé trên tuyến tính phí.mp4` | 47,50 s | |
| 09 | `Quét vé thành công có mạng.mp4` | 18,94 s | |
| 10 | `Quét vé thành công - không có mạng của máy khách hàng và máy quét - và bật mạng tự đồng bộ.mp4` | 50,17 s | |
| 11 | `Xem lịch sử - nộp chứng minh hồ sơ.mp4` | 40,64 s | |
| 12 | `WebAdmin.mp4` | 145,63 s | |

Tổng sau khi cắt: khoảng 9 phút 50 giây.

## 3. BẮT BUỘC: che thông tin bí mật VNPAY

Trong 3 file **05, 06, 07** (`Đặt vé - thanh toán thành công`, `Yêu cầu hoàn tiền`, `Đặt vé - miễn phí`), phía sau cửa sổ giả lập điện thoại có cửa sổ Gmail hiển thị email cấu hình merchant VNPAY, **đọc rõ được chuỗi bí mật `vnp_HashSecret`** (file 05 xuất hiện từ khoảng giây 12 đến hết; file 06, 07 xuất hiện suốt clip).

- Cửa sổ giả lập điện thoại nằm bên trái, mép phải ở khoảng **x = 690 px** (theo độ phân giải gốc 2558 px).
- Che **toàn bộ vùng x ≥ 690 px, toàn chiều cao, suốt cả clip** với 3 file này, làm **trước khi scale**. Dùng tô kín: `drawbox=x=690:y=0:w=iw-690:h=ih:color=0xF3F5F8@1:t=fill`
- Sau khi xuất, **kiểm tra lại**: trích ảnh tại giây 15, 25, 40 của file 05, giây 5 và 20 của file 06, giây 5 của file 07 (sau xử lý), xác nhận vùng Gmail đã bị che kín và cửa sổ điện thoại bên trái không bị che mất. Không in chuỗi bí mật ra log hay báo cáo.
- Các file khác không có Gmail, không cần che.

## 4. Chuẩn hóa trước khi nối

Mỗi clip (sau khi cắt/che):
- Scale giữ tỉ lệ về chiều rộng 1920, rồi pad giữa thành **1920 x 1080**, nền `0xF3F5F8` (xám rất nhạt): `scale=1920:-2,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0xF3F5F8`
- `fps=30`, `format=yuv420p`, mã hóa H.264 (`libx264 -crf 20 -preset medium`).
- Âm thanh: clip 00 dùng `âm thanh mở đầu.aac` (AAC 48 kHz stereo, pad im lặng cho bằng thời lượng hình); các clip demo dùng track im lặng `anullsrc=r=48000:cl=stereo` có cùng thời lượng. Tất cả cùng thông số để nối bằng concat.
- Đặt tên `seg00.mp4` … `seg12.mp4`, nối theo thứ tự mục 2.

## 5. Phụ đề

Tạo `SmartBus_Demo.srt` (UTF-8). Thời gian dưới đây là **tương đối trong từng clip**; mốc tuyệt đối = tổng thời lượng **thực tế** (ffprobe) của các seg trước nó + thời gian tương đối. Câu dài thì xuống 2 dòng, mỗi dòng tối đa ~45 ký tự.

**Clip 00 – mở đầu:** có giọng nói. Không tự bịa phụ đề. Nếu máy có Whisper (hoặc công cụ chuyển giọng nói thành chữ tiếng Việt) thì chép lại đúng lời và hiển thị; nếu không có thì **hỏi người dùng** lời đọc, hoặc để trống phụ đề đoạn này.

**Clip 01 – Đăng ký – Đăng nhập (57,33 s)**
- 0 – 4: Màn hình đăng nhập SmartBus – hành khách chọn "Tạo tài khoản"
- 4 – 36: Đăng ký tài khoản hành khách: nhập họ tên, email, số điện thoại, mật khẩu
- 36 – 42: Hệ thống kiểm tra trùng: số điện thoại đã được sử dụng sẽ bị từ chối
- 42 – 47: Nhập lại số điện thoại và tạo tài khoản thành công
- 47 – 52: Đăng nhập bằng tài khoản vừa tạo
- 52 – 57,3: Đăng nhập thành công, chuyển sang bước cập nhật thông tin hành chính

**Clip 02 – Cập nhật thông tin (36,17 s)**
- 0 – 3: Trang chủ hành khách
- 3 – 15: Cập nhật thông tin hành chính: số CCCD, Tỉnh/Thành phố, Phường/Xã, địa chỉ
- 15 – 18: Hệ thống từ chối khi email, số điện thoại hoặc CCCD đã được sử dụng
- 18 – 21: Sửa lại số CCCD, lưu thông tin thành công
- 21 – 30: Xác thực định danh bằng ảnh CCCD (mô phỏng); có thể chọn VNeID, thẻ ngân hàng, ví điện tử
- 30 – 36,2: Tài khoản đã được định danh – hệ thống cấp thẻ đi xe miễn phí 134 tuyến

**Clip 03 – Tra cứu tuyến xe (36,70 s)**
- 0 – 9: Tra cứu tuyến xe, lọc theo chính sách giá vé: tất cả, miễn phí theo NQ 09/2026, tính phí
- 9 – 21: Tìm tuyến theo mã hoặc tên tuyến
- 21 – 24: Chi tiết tuyến tính phí 61-05: lộ trình chiều đi và chiều về
- 24 – 36,7: Chi tiết tuyến miễn phí 01: giờ hoạt động, cự ly, danh sách trạm hai chiều

**Clip 04 – Đặt vé – thanh toán thất bại (42,47 s)**
- 0 – 7: Mua vé: chọn loại tuyến "Các tuyến xe buýt khác" (tuyến tính phí)
- 7 – 17: Chọn tuyến 05, chiều đi, điểm lên – điểm xuống; giá vé theo chặng 10.000 – 30.000 đ
- 17 – 31: Thanh toán qua VNPAY (môi trường sandbox): chọn phương thức thanh toán
- 31 – 38: Hành khách hủy thanh toán trên trang VNPAY
- 38 – 42,5: Giao dịch không thành công: đơn hàng giữ trạng thái chờ thanh toán, chưa phát hành vé

**Clip 05 – Đặt vé – thanh toán thành công (50,80 s)**
- 0 – 8: Thanh toán lại qua VNPAY: chọn thẻ nội địa, ngân hàng NCB
- 8 – 30: Nhập thông tin thẻ NCB thử nghiệm của VNPAY sandbox
- 30 – 38: Xác thực OTP và thanh toán
- 38 – 42: Thanh toán thành công – vé được phát hành khi máy chủ nhận thông báo IPN hợp lệ từ VNPAY
- 42 – 50,8: Vé lượt đã vào ví, mã QR động tự làm mới sau mỗi 30 giây

**Clip 06 – Yêu cầu hoàn tiền (36,27 s)**
- 0 – 24: Hủy vé trong thời gian cho phép: hoàn 90% giá vé; nhập tài khoản nhận hoàn tiền
- 24 – 30: Xác nhận hủy vé – vé mất hiệu lực ngay
- 30 – 36,3: Vé đã hủy, yêu cầu hoàn tiền ở trạng thái chờ hoàn tiền

**Clip 07 – Đặt vé miễn phí (10,87 s)**
- 0 – 2: Chọn "134 tuyến xe buýt miễn phí" (NQ 09/2026)
- 2 – 10,9: Thẻ đi xe miễn phí với mã QR động, tự làm mới sau mỗi 30 giây

**Clip 08 – Quét vé trên tuyến tính phí (47,50 s)** *(trái: máy hành khách; phải: điện thoại soát vé)*
- 0 – 8: Nhân viên đăng nhập ứng dụng soát vé trên điện thoại thật
- 8 – 30: Chọn thiết bị soát vé, tuyến tính phí và chuyến xe đang chạy, tải gói kiểm tra
- 30 – 35: Phiên soát vé đang hoạt động
- 35 – 43: Quét mã QR thẻ miễn phí của hành khách
- 43 – 47,5: Từ chối: thẻ miễn phí không áp dụng cho tuyến tính phí

**Clip 09 – Quét vé thành công có mạng (18,94 s)**
- 0 – 5: Chọn tuyến miễn phí 01, bắt đầu phiên và tải gói kiểm tra
- 5 – 11: Quét thẻ miễn phí của hành khách
- 11 – 18,9: Vé hợp lệ – mời hành khách lên xe; lượt quét được đồng bộ ngay về máy chủ

**Clip 10 – Quét vé không có mạng và tự đồng bộ (50,17 s)**
- 0 – 8: Chọn tuyến 03 (Bến Thành – Thạnh Xuân), bắt đầu phiên soát vé
- 8 – 20: Tắt mạng trên máy soát vé và máy hành khách
- 20 – 29: Máy hành khách ở chế độ ngoại tuyến vẫn hiển thị mã QR động
- 29 – 33: Máy soát vé xác thực ngoại tuyến: vé hợp lệ, lượt quét lưu vào hàng đợi đồng bộ
- 33 – 42: Bật lại mạng
- 42 – 50,2: Ứng dụng tự đồng bộ lượt quét về máy chủ, hàng đợi trở về 0

**Clip 11 – Xem lịch sử – nộp minh chứng hồ sơ (40,64 s)**
- 0 – 10: Lịch sử lượt đi: các lượt quét ngoại tuyến đã được ghi nhận sau khi đồng bộ
- 10 – 17: Hồ sơ ưu tiên: chọn nhóm đối tượng (học sinh, sinh viên / người cao tuổi)
- 17 – 34: Tải ảnh minh chứng và gửi hồ sơ
- 34 – 40,6: Hồ sơ đang chờ quản trị viên xét duyệt

**Clip 12 – Web quản trị (145,63 s)**
- 0 – 12: Web quản trị – Bảng điều khiển tổng quan
- 12 – 21: Quản lý tuyến xe và chính sách miễn phí / tính phí
- 21 – 39: Lộ trình tuyến: lộ trình hai chiều, thêm trạm vào lộ trình
- 39 – 48: Quản lý trạm dừng
- 48 – 69: Phương tiện: thêm xe, in mã QR dán trên xe
- 69 – 72: Thiết bị soát vé
- 72 – 99: Chuyến xe: tạo chuyến xe theo lộ trình
- 99 – 102: Biểu giá vé
- 102 – 105: Nhóm đối tượng ưu tiên
- 105 – 114: Duyệt hồ sơ ưu tiên của hành khách
- 114 – 126: Vé điện tử: theo dõi, tạm khóa và mở khóa vé
- 126 – 141: Xử lý yêu cầu hoàn tiền
- 141 – 145,6: Nhật ký soát vé và cảnh báo gian lận

## 6. Gắn phụ đề và xuất

- Burn phụ đề vào video: font **Tahoma**, cỡ ~26 (theo khung 1080p), chữ trắng, viền đen 2 px, nền hộp đen mờ 50%, căn giữa dưới cùng, cách lề dưới ~40 px. Ví dụ: `subtitles=SmartBus_Demo.srt:force_style='FontName=Tahoma,FontSize=26,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=3,BackColour=&H80000000,Outline=2,Alignment=2,MarginV=40'` (đường dẫn file srt trên Windows cần escape dấu `:` và `\`).
- Xuất: `C:\Users\nguye\Videos\SmartBus_Demo_NguyenPhuocThinh_1150070040.mp4` (H.264 + AAC, `-movflags +faststart`). Giữ thêm bản không phụ đề `..._KhongPhuDe.mp4` và file `.srt` cạnh đó.
- Kiểm tra cuối: ffprobe thời lượng (~9 phút 50 giây), độ phân giải 1920x1080; trích 1 ảnh mỗi clip để xem phụ đề hiển thị đúng và vùng Gmail ở clip 05–07 đã bị che.

## 7. Không làm

- Không thêm nội dung, nhạc nền, hiệu ứng ngoài yêu cầu.
- Không upload video lên đâu. Người dùng tự upload Drive sau khi xem lại.
- Không sửa/xóa file gốc và thư mục `Clone\`.
