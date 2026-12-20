# Kịch bản quay video demo SmartBus (12/12/2026)

Hình thức: **đoạn đầu có giọng nói** (giới thiệu bản thân, đề tài) → **các đoạn demo không tiếng**, sau đó dùng Codex CLI ghép phụ đề theo cột "Phụ đề" bên dưới.
Thời lượng dự kiến: 8–10 phút. Môi trường dựng theo `context/CONTEXT_SUA_PPT_VA_NOP_BAI_2026-12-11.md` mục 6.

## A. Chuẩn bị trước khi quay

- [ ] Backend chạy cổng 5056, Web Admin chạy `http://localhost:5173`, ngrok chạy đúng domain đã đăng ký IPN với VNPAY.
- [ ] **MuMu = máy hành khách** (đã cài bản development build, `adb reverse` xong).
- [ ] **Điện thoại thật = máy soát vé** (cần camera để quét QR trên màn hình MuMu).
- [ ] Mở sẵn slide `NguyenPhuocThinh_1150070040_SlideBaoVe.pptx` (dùng slide 1 cho đoạn giới thiệu, slide 7 cho kiến trúc).
- [ ] Chuẩn bị 1 số CCCD giả 12 số (vd `079203001234`) để đăng ký tài khoản mới; thẻ NCB thử nghiệm của VNPAY sandbox.
- [ ] Tắt thông báo cá nhân trên máy tính, MuMu, điện thoại. Không mở `secrets.json`, không hiện chuỗi bí mật VNPAY.
- [ ] Phần mềm quay: OBS (quay màn hình máy tính có cửa sổ MuMu + trình duyệt). Màn hình điện thoại: dùng `scrcpy` chiếu lên máy tính để quay chung, hoặc quay riêng bằng chức năng ghi màn hình của điện thoại.
- [ ] **Ghi lại mốc thời gian** bắt đầu mỗi cảnh (hoặc quay mỗi cảnh thành 1 file riêng `Canh01.mp4`, `Canh02.mp4`…) để Codex ghép phụ đề chính xác.
- [ ] Không bấm "Thanh toán mô phỏng → Thất bại" (lỗi đã biết, chưa sửa).

## B. Đoạn mở đầu – có giọng nói (~45–60 giây)

Hình: slide 1 (bìa) hoặc camera mặt + slide. Lời đọc:

> Em chào quý thầy cô. Em tên là Nguyễn Phước Thịnh, mã số sinh viên 1150070040, lớp 11_ĐH_TMĐT, Khoa Công nghệ Thông tin, Trường Đại học Tài nguyên và Môi trường Thành phố Hồ Chí Minh.
>
> Đề tài đồ án tốt nghiệp của em là: "Xây dựng hệ thống xác thực và quản lý lượt đi xe buýt sử dụng mã QR động, chữ ký số và cơ chế xác thực ngoại tuyến", dưới sự hướng dẫn của thầy Thạc sĩ Từ Thanh Trí.
>
> Hệ thống SmartBus hỗ trợ triển khai Nghị quyết 09/2026 của Hội đồng nhân dân Thành phố Hồ Chí Minh về hỗ trợ 100% giá vé xe buýt. Hệ thống gồm ba phân hệ: ứng dụng dành cho hành khách, ứng dụng dành cho nhân viên soát vé và trang web quản trị.
>
> Sau đây em xin trình bày phần demo các chức năng chính của hệ thống.

## C. Các cảnh demo – không tiếng

Thứ tự quay **bắt buộc**: làm hết phần hành khách (mua vé) **trước** rồi mới mở phiên soát vé, vì gói soát vé chỉ chứa vé có lúc tải.

| Cảnh | Thiết bị | Thao tác | Phụ đề | Thời lượng |
| --- | --- | --- | --- | --- |
| 01 | Slide 7 | Hiện sơ đồ kiến trúc Client – Server, dừng 5 giây | Kiến trúc Client – Server: 2 ứng dụng di động và Web quản trị cùng kết nối máy chủ SmartBus API | 8s |
| 02 | MuMu | Mở app → **Tạo tài khoản** → nhập họ tên, email, SĐT, mật khẩu → đăng ký → đăng nhập | Hành khách đăng ký tài khoản và đăng nhập ứng dụng SmartBus | 40s |
| 03 | MuMu | **Hồ sơ cá nhân** → nhập thông tin hành chính (Tỉnh/Thành – Phường/Xã) → **Lưu thông tin** → **Xác thực ngay** (CCCD/VNeID mô phỏng) → thành công | Hành khách xác thực định danh (VNeID/CCCD – mô phỏng). Sau khi xác thực, hệ thống tự cấp thẻ đi xe miễn phí 134 tuyến | 45s |
| 04 | MuMu | Trang chủ → **Mở ví vé QR của tôi** → chọn **134 tuyến miễn phí** → hiện thẻ miễn phí, để yên **qua 1 lần đổi mã** (đồng hồ đếm 30 giây) | Thẻ đi xe miễn phí hiển thị mã QR động, tự đổi mã sau mỗi 30 giây để chống chụp màn hình và chia sẻ vé | 40s |
| 05 | MuMu | **Tra cứu tuyến xe** → lọc tuyến miễn phí / tính phí → mở 1 tuyến xem chi tiết | Tra cứu 158 tuyến xe buýt, lọc theo chính sách miễn phí hoặc tính phí | 25s |
| 06 | MuMu | **Mua vé tuyến tính phí** → chọn 1 tuyến (vd 61-3 hoặc 62-8) → chọn chiều, điểm lên, điểm xuống → **Tính lại giá** → **Mua vé** | Mua vé tuyến tính phí: chọn điểm lên – điểm xuống, giá vé được tính theo số vùng đi qua | 40s |
| 07 | MuMu + trình duyệt | **Thanh toán qua VNPAY** → trang VNPAY sandbox: chọn thẻ nội địa → ngân hàng NCB → nhập thẻ thử nghiệm, OTP → thanh toán → trang kết quả → quay lại app, app báo thành công và mở ví vé | Thanh toán qua cổng VNPAY (môi trường sandbox). Đơn hàng chỉ được xác nhận khi máy chủ nhận thông báo IPN hợp lệ từ VNPAY, sau đó vé được phát hành | 70s |
| 08 | MuMu | **Ví vé QR** → mở vé vừa mua → QR động của vé lượt | Vé lượt đã phát hành, có chữ ký số và mã QR động | 15s |
| 09 *(tùy chọn)* | MuMu | Mua thêm 1 vé → thanh toán VNPAY → **Hủy vé** trên vé đó → nhập tài khoản nhận hoàn tiền → gửi → **Yêu cầu hoàn tiền của tôi** | Hủy vé trong thời gian cho phép và gửi yêu cầu hoàn tiền | 50s |
| 10 *(tùy chọn)* | MuMu | Tắt mạng MuMu (chế độ máy bay) → mở **Ví vé QR** → QR vẫn hiển thị → bật mạng lại | Khi điện thoại hành khách mất mạng, ví vé vẫn hiển thị mã QR động | 20s |
| 11 | Điện thoại | Đăng nhập `soatve01@smartbus.vn` → chọn **đúng tuyến và chiều của vé đã mua ở cảnh 06** → **Bắt đầu phiên & tải gói offline** | Nhân viên soát vé mở phiên làm việc và tải gói kiểm tra về máy (khóa công khai, danh sách vé hợp lệ) | 30s |
| 12 | Điện thoại | **Tắt Wi-Fi và dữ liệu di động** trên điện thoại (cho thấy biểu tượng mất mạng) | Máy soát vé chuyển sang chế độ ngoại tuyến | 10s |
| 13 | Điện thoại + MuMu | **Mở camera quét vé** → quét QR vé lượt đang hiện trên MuMu → màn hình xanh "Vé hợp lệ – mời hành khách lên xe" | Soát vé không cần mạng: máy kiểm tra 5 lớp (định dạng, phạm vi tuyến, chữ ký số, mã TOTP, chống quét trùng) – vé hợp lệ | 25s |
| 14 | Điện thoại + MuMu | Quét lại **cùng vé** đó → máy từ chối "Vé đã sử dụng" | Quét lại cùng một vé trên cùng chuyến: hệ thống từ chối do vé đã sử dụng | 15s |
| 15 | Điện thoại + MuMu | Trên MuMu mở **thẻ miễn phí** → quét bằng điện thoại → máy báo thẻ không áp dụng cho tuyến tính phí | Thẻ miễn phí bị từ chối trên tuyến tính phí (sai phạm vi tuyến) | 20s |
| 16 | Điện thoại | Bật lại mạng → **Hàng đợi đồng bộ** → **Đồng bộ ngay** → báo đã đồng bộ | Khi có mạng trở lại, máy soát vé tự đồng bộ các lượt quét về máy chủ để đối soát và phát hiện quét trùng giữa nhiều máy | 20s |
| 17 *(tùy chọn)* | Điện thoại | **Tra cứu khẩn cấp (CCCD/SĐT)** → nhập SĐT/CCCD của hành khách → kết quả hiển thị dạng che số | Tra cứu khẩn cấp khi hành khách không mở được vé; thông tin cá nhân hiển thị dạng che số | 25s |
| 18 *(tùy chọn)* | Điện thoại | Chọn tuyến **miễn phí** → bắt đầu phiên mới → quét thẻ miễn phí → hợp lệ | Thẻ miễn phí được chấp nhận trên tuyến thuộc Nghị quyết 09/2026 | 30s |
| 19 | Trình duyệt | Đăng nhập `admin@smartbus.vn` → **Bảng điều khiển** | Quản trị viên đăng nhập Web quản trị: bảng điều khiển tổng quan | 15s |
| 20 | Trình duyệt | **Tuyến xe** → cột chính sách miễn phí / tính phí | Quản lý 158 tuyến và chính sách miễn phí / tính phí | 15s |
| 21 | Trình duyệt | **Nhật ký soát vé** → thấy các lượt vừa quét ở cảnh 13–15 kèm lý do từ chối | Nhật ký soát vé ghi nhận mọi lượt quét kèm kết quả và lý do từ chối | 20s |
| 22 | Trình duyệt | **Đơn hàng** → đơn vừa thanh toán VNPAY (đã thanh toán) | Theo dõi đơn hàng và giao dịch thanh toán VNPAY | 15s |
| 23 *(nếu có cảnh 09)* | Trình duyệt | **Yêu cầu hoàn tiền** → mở yêu cầu → xử lý | Quản trị viên xử lý yêu cầu hoàn tiền của hành khách | 25s |
| 24 | Trình duyệt | **Cảnh báo** → danh sách cảnh báo gian lận (dữ liệu sẵn có) | Danh sách cảnh báo gian lận (ví dụ quét trùng giữa nhiều máy) để quản trị viên xử lý | 15s |
| 25 | Slide 15 | Hiện slide cảm ơn 5 giây | Cảm ơn quý thầy cô đã theo dõi | 6s |

Ghi chú:
- Tên nút trong bảng lấy theo giao diện hiện tại; nếu khác thì làm theo giao diện, chỉ cần phụ đề đúng ý.
- Quét trùng **giữa hai máy** chưa thử với 2 điện thoại thật (báo cáo ghi rõ), nên video không quay tình huống này; cảnh 24 chỉ trình bày danh sách cảnh báo.
- Nếu VNPAY không gọi IPN (đơn không chuyển "Đã thanh toán"): kiểm tra ngrok và IPN URL trên trang merchant (context mục 6.6) trước khi quay lại cảnh 07.
- Trang Return qua ngrok bản free hiện trang cảnh báo của ngrok, bấm **Visit Site**; có thể cắt đoạn này khi dựng.

## D. Giao cho Codex CLI ghép phụ đề

Sau khi quay, đặt các file vào một thư mục (vd `E:\Video\SmartBus\`): `00_GioiThieu.mp4`, `Canh01.mp4`… hoặc 1 file dài kèm danh sách mốc thời gian. Gợi ý lệnh/nội dung giao cho Codex:

```
Đọc context/KICH_BAN_VIDEO_DEMO_2026-12-12.md (cột "Phụ đề" của mục C).
Trong thư mục E:\Video\SmartBus có 00_GioiThieu.mp4 (có tiếng) và các file CanhXX.mp4 (không tiếng).
1. Tạo file SmartBus_Demo.srt: phụ đề đoạn giới thiệu theo lời đọc mục B; mỗi cảnh demo dùng câu "Phụ đề" tương ứng, hiện suốt thời lượng cảnh (câu dài thì tách 2 dòng, tối đa ~42 ký tự/dòng).
2. Dùng ffmpeg nối các file theo thứ tự, chuẩn hóa 1920x1080, 30fps; đoạn không tiếng thêm track âm thanh im lặng để nối được.
3. Burn phụ đề vào video (font Tahoma, cỡ vừa, chữ trắng viền đen, đặt dưới cùng), xuất SmartBus_Demo_NguyenPhuocThinh_1150070040.mp4.
Không chèn thêm nội dung ngoài kịch bản.
```

Xong upload Drive (quyền "Bất kỳ ai có đường liên kết"), dán link vào `E:\Project\NguyenPhuocThinh_1150070040_NopBai_DATN\Link_GitHub_va_Video_Demo.txt`.
