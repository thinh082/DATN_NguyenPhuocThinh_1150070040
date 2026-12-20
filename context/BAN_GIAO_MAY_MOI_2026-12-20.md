# Bàn giao sang máy mới (20/12/2026)

Máy cũ ngừng dùng cho đồ án. Mọi thứ cần thiết nằm trên GitHub + các file chép tay dưới đây.

## 1. Trạng thái đồ án

- Đã nộp hồ sơ cuối (12/12/2026) qua email cho dklien@hcmunre.edu.vn, Cc tuthanhtri@hcmunre.edu.vn.
- Repo nộp bài (sạch, chỉ code): https://github.com/thinh082/NguyenPhuocThinh_1150070040_DATN_11TMDT — `Server/`, `Client/`, `Admin/`, `SetupKhoa/`, `README.md` (không có Server.Tests).
- Repo làm việc (repo này): https://github.com/thinh082/DATN_NguyenPhuocThinh_1150070040 — code đầy đủ + `Server.Tests/`, báo cáo Word/PDF, slide, sơ đồ draw.io, ảnh, script và context.
- Video demo: https://drive.google.com/file/d/1THHARFOpGnn_PuIe_YDqEhPBY4gzssLQ/view?usp=sharing
- Slide bảo vệ mới: `word/NopBai_DATN_1150070040/NguyenPhuocThinh_1150070040_SlideBaoVe.pptx/.pdf` (tạo bằng `word/tools/tao_slide_bao_ve_2026-12-12.py`, cần `pip install python-pptx==1.0.2`).
- Báo cáo DATN: `word/NopBai_DATN_1150070040/NguyenPhuocThinh_1150070040_BaoCaoDATN.docx/.pdf`; giải trình: `..._BaoCaoGiaiTrinh.docx/.pdf`.

## 2. Không có trong Git – phải chép tay (USB/Drive riêng)

| File | Vị trí máy cũ | Ghi chú |
| --- | --- | --- |
| Folder hồ sơ nộp bài | `E:\Project\NguyenPhuocThinh_1150070040_NopBai_DATN` | Báo cáo, giải trình, slide, `CSDL_va_DuLieu/` (`SmartBusDb_20261211.bak`, `xe_buyt_tphcm_2025.xlsx`, NQ09), file link |
| `secrets.json` | `%APPDATA%\Microsoft\UserSecrets\1b22e6fb-5da0-406f-98d0-8b8b35e2e4e6\secrets.json` | Khóa ký vé, JWT, AES, VNPAY, Cloudinary. Chỉ cần nếu muốn dùng dữ liệu cũ trong `.bak`. Không đưa lên Git |
| Video gốc | `C:\Users\nguye\Videos\Screen Recordings\`, `C:\Users\nguye\Videos\Video_demo.mp4` | Tùy chọn, bản cuối đã có trên Drive |
| `db_backup/*.bak` cũ | `db_backup/` trong repo này (bị .gitignore) | Bản 29/11 và 09/12, không cần nếu đã có bản 11/12 |

`Client/.env.local` chỉ chứa `EXPO_PUBLIC_API_BASE_URL`, tạo lại theo IP máy mới.

## 3. Dựng lại trên máy mới

Làm theo `context/CONTEXT_SUA_PPT_VA_NOP_BAI_2026-12-11.md` mục 6 (công cụ, khôi phục CSDL, đổi chuỗi kết nối, ngrok + VNPAY, MuMu, build Android).

Lưu ý build Android trên Windows: đường dẫn CMake có thể quá dài (lỗi "Filename too long"). Máy cũ từng dùng JDK riêng ở `%LOCALAPPDATA%\SmartBusBuildTools` (xem `context/CAP_NHAT_SOAT_VE_HAI_CHIEU_2026-12-02.md`); máy mới chỉ cần JDK 17 bất kỳ, nên đặt repo ở đường dẫn ngắn (ví dụ `E:\SB\`) và bật long paths của Windows/Git (`git config --global core.longpaths true`).

## 4. Việc còn mở (không bắt buộc)

- Lỗi thanh toán mô phỏng "Thất bại" gán `DonHang.trangThai='ThatBai'` vi phạm `CK_DonHang_trangThai` (nên giữ `ChoThanhToan`).
- Báo cáo Bảng 3.3 có chữ cụt "Nhận đúng xe, tuyế.".
- Repo cũ: 2 commit cũ trên GitHub có dòng `Co-Authored-By` (không ảnh hưởng repo nộp bài).
