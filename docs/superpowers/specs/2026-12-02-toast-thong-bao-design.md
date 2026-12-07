# Thiết kế: Toast thông báo (mobile + web) và chỉnh kích thước giao diện web admin

## Mục tiêu

Thay các khối chữ thông báo cứng nằm trên giao diện (khung đỏ `ErrorBanner` trên mobile, `<div className="error">` trên web) và các hộp thoại chỉ để báo tin (`Alert.alert` không có nút hành động, `alert()` trình duyệt) bằng toast nổi, tự ẩn:

- Thành công: xanh lá
- Cảnh báo (thiếu/ sai dữ liệu nhập, đang ngoại tuyến, chưa có dữ liệu): vàng
- Lỗi (máy chủ/ mạng thất bại): đỏ

Đồng thời trên web admin: thu nhỏ phần tiêu đề trang (`.page-heading`) còn khoảng một nửa chiều cao và tăng cỡ chữ vùng bảng dữ liệu.

## Quyết định đã chốt với người dùng

1. Tự viết toast, không thêm thư viện (giữ tương thích Expo Go).
2. Mobile: chuyển mọi `Alert.alert` chỉ báo tin sang toast; GIỮ NGUYÊN `Alert.alert` có nút hành động (`Thử lại`, `Quét lại` trong `QuetQrXeScreen.tsx`).
3. Ô trạng thái kết quả quét trên màn Soát vé (`message` / `styles.statusText` trong `SoatVeScreen.tsx`) giữ nguyên, KHÔNG thêm toast cho nó.
4. Lỗi tải dữ liệu có nút "Thử lại" (`TuyenVaLichSu.tsx`): hiện toast đỏ, giữ nút "Thử lại" trên màn hình, bỏ khối chữ lỗi.
5. Web: thêm toast xanh khi lưu/ tạo/ thao tác thành công (hiện chưa có phản hồi nào).

## Thiết kế

- Mỗi bên có một **store toast toàn cục** (không cần Provider/hook) với `showToast(message, type)` gọi được ở mọi nơi, kể cả hàm ngoài component (`downloadCsv`, `xemMinhChung` trên web).
- Một component `ToastViewport` đọc store qua `useSyncExternalStore` và vẽ danh sách toast.
- Hành vi store: tối đa 3 toast; tự ẩn sau 3500 ms; bấm vào toast để đóng; bỏ qua message rỗng/ toàn khoảng trắng; message + type trùng với toast đang hiện thì không thêm bản mới mà khởi động lại thời gian ẩn.
- Mobile: `Modal` của React Native vẽ trên mọi thứ, nên đặt thêm `<ToastViewport />` bên trong các Modal có phát toast.
- Web: viewport cố định góc trên phải, z-index cao hơn modal backdrop (30).

## Ngoài phạm vi

- Thông điệp hướng dẫn tĩnh (`thongBao` trong `QuetQrXeScreen.tsx`), ô trạng thái soát vé, `window.confirm` xác nhận khóa/ hủy trên web.
- Không đổi nội dung chữ của thông báo, không đổi backend.
