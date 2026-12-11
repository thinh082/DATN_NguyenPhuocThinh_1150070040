# Giao việc: chụp 6 ảnh app hành khách trên MuMu (giai đoạn 1 – phần App hành khách)

Repo: `E:\Project\DATN_NguyenPhuocThinh_1150070040`, nhánh `main`. Kế hoạch gốc: `context/PLAN_CHUP_ANH_VA_SUA_WORD_2026-12-09.md` (Giai đoạn 1, bảng "App hành khách").
Không sửa code nghiệp vụ, không sửa Word, không commit/push.

## Hiện trạng môi trường (đã sẵn)
- Backend đang chạy: `http://localhost:5056` (PID 23556). Web Admin: `http://localhost:5173` (PID 23452). KHÔNG tắt/khởi động lại hai tiến trình này.
- MuMu emulator đã kết nối adb: `127.0.0.1:16384` (SM-A536E, Android 12, x86_64). Chỉ dùng thiết bị này (`adb -s 127.0.0.1:16384 ...`).
- App CHƯA cài trên MuMu (package `com.anonymous.Client`).
- `Client/.env.local`: `EXPO_PUBLIC_API_BASE_URL=http://127.0.0.1:5056` → cần `adb -s 127.0.0.1:16384 reverse tcp:5056 tcp:5056`. Nếu MuMu không hỗ trợ reverse thì tạm đổi `.env.local` sang `http://192.168.1.7:5056` (IP máy) và trả lại như cũ khi xong.
- Đọc `Client/AGENTS.md` (Expo SDK 58). App cần development build (Expo Go không có SQLCipher).

## Bước chuẩn bị
1. `adb -s 127.0.0.1:16384 reverse tcp:5056 tcp:5056`
2. `cd Client && npx expo run:android --device` (chọn thiết bị 127.0.0.1:16384; nếu hỏi tương tác, dùng biến/flag phù hợp hoặc `ANDROID_SERIAL=127.0.0.1:16384`). Chờ cài xong và Metro chạy.
3. Đăng nhập hành khách: `thinh@smartbus.vn` / `123456`.
4. Chụp màn hình bằng `adb -s 127.0.0.1:16384 exec-out screencap -p > word/screenshots/<Ten>.png`. Ảnh dọc, không có thông báo hệ thống che nội dung; chờ hết toast/loading rồi mới chụp.
   Lưu ý: ví vé bật FLAG_SECURE nên ảnh QR có thể ra màn đen. Nếu bị đen, ghi lại hiện tượng (đó là kết quả đúng của chặn chụp màn hình) và báo; KHÔNG tắt FLAG_SECURE trong code.

## 6 ảnh cần chụp (lưu vào `word/screenshots/`)
| # | File | Cách tạo màn hình |
|---|---|---|
| 1 | `App_05_MuaVeTinhPhi.png` (ghi đè ảnh cũ) | Trang chủ → Ví vé QR → "Các tuyến xe buýt tính phí" → cuộn tới phần **Mua vé tuyến tính phí**, thấy các thẻ có nút **"Chọn tuyến"** (ưu tiên khung có tuyến 62-8). |
| 2 | `App_10_ChiTietTuyen_ChonChang.png` | Bấm "Chọn tuyến" ở tuyến **62-8** → sheet chi tiết tuyến: chọn chiều, điểm lên = mốc đầu, điểm xuống = một mốc giữa tuyến → hiện vùng lên/xuống, giá chặng, thực thu. Chụp khi đã có giá. |
| 3 | `App_11_ViVe_Chang_HuyVe.png` | Từ màn trên bấm Mua vé → modal thanh toán mô phỏng → **Thanh toán** (thành công) → quay lại ví vé tính phí: vé mới có dòng **"Chặng: A → B"** và nút **Hủy vé**. |
| 4 | `App_12_HuyVe_Form.png` | Trong vòng 15 phút sau khi mua, bấm **Hủy vé** trên vé vừa mua → sheet hiện số tiền thực trả, % hoàn, **số tiền hoàn**, hạn hủy; điền form: ngân hàng "Vietcombank", STK "0123456789", tên "NGUYEN PHUOC THINH", SĐT "0901234567", lý do "Đổi kế hoạch". Chụp khi form đã điền, CHƯA bấm xác nhận. |
| 5 | `App_13_YeuCauHoanTien.png` | Bấm **Xác nhận hủy vé** (xác nhận lần 2 nếu có) → mở mục yêu cầu hoàn tiền của tôi: trạng thái **Chờ hoàn tiền**, số tiền hoàn, STK `****6789`. |
| 6 | `App_14_ViVe_NgoaiTuyen.png` | Mua thêm 1 vé lượt bất kỳ (hoặc dùng thẻ miễn phí nếu tài khoản đã xác thực) để ví có vé đang hoạt động → bật chế độ máy bay trên MuMu (hoặc `adb -s 127.0.0.1:16384 shell cmd connectivity airplane-mode enable`; nếu không được thì `svc wifi disable` + `svc data disable`) → mở lại ví vé: QR vẫn hiển thị và đếm ngược, app báo ngoại tuyến. Chụp xong bật mạng lại. |

Nếu một bước không làm được (ví dụ tuyến 62-8 không có nút Chọn tuyến, thanh toán lỗi, ảnh đen do FLAG_SECURE), dừng ở bước đó, chụp màn hình lỗi với hậu tố `_LOI.png` và ghi lý do; không tự sửa code.

## Dọn dẹp và báo lại
- Bật lại mạng MuMu; nếu đã đổi `.env.local` thì trả lại `http://127.0.0.1:5056`.
- Không tắt Backend/Admin. Có thể để Metro chạy.
- Báo lại: danh sách 6 file (đường dẫn, kích thước ảnh), ảnh nào đạt/không đạt và lý do; mã vé, mã yêu cầu hoàn tiền đã tạo (để người dùng chụp tiếp phía Admin).
