# Giao việc: Cập nhật báo cáo Word theo 2 chức năng mới (giá vé theo vùng, hủy vé – hoàn tiền), kèm ERD và Class

Repo: `E:\Project\DATN_NguyenPhuocThinh_1150070040`, nhánh `main`.
File báo cáo: `word/NopBai_DATN_1150070040/NguyenPhuocThinh_1150070040_BaoCaoDATN.docx`.
KHÔNG xuất PDF. Không commit, không push. Không sửa code (Server, Client, Admin, SQL).

## 0. Nguồn sự thật (đọc hết trước khi viết)
Word chỉ được mô tả đúng những gì code đang có. Đọc:
- `context/GIA_VE_THEO_CHANG_2026-12-08.md` (thiết kế đã triển khai + bảng 24 tuyến), `context/PROMPT_GIA_VE_THEO_VUNG.md`.
- `context/HUY_VE_HOAN_TIEN_2026-12-08.md`, `context/PROMPT_HUY_VE_HOAN_TIEN.md`.
- `Server/Database/10_gia_ve_theo_chang.sql`, `Server/Database/11_huy_ve_hoan_tien.sql` (cấu trúc bảng chính xác).
- `Server/Services/VeService.cs`, `Server/Services/VeService.HuyVe.cs`, `Server/Controllers/AdminController.HoanTien.cs`, `Client/ChiTietMuaVeModal.tsx`, `Client/HuyVeModal.tsx`.
Nếu prompt này khác code, theo code và ghi lại chỗ khác.

## 1. Quy tắc
1. Sao lưu trước khi sửa: `...BaoCaoDATN.backup_truoc_gia_vung_huy_ve_2026-12-08.docx`.
2. Dùng style có sẵn: `Heading 2/3`, `Normal`, `DanhMucSoDo` (chú thích sơ đồ), `DanhMucBang` (chú thích bảng), `DanhMucHinh`. Bảng cấu trúc CSDL theo đúng mẫu 3 cột "Tên cột | Kiểu dữ liệu | Ghi chú" như Bảng 2.27, 2.29.
3. Văn phong học thuật tiếng Việt, câu ngắn. KHÔNG dùng chữ "đề xuất" để mô tả chức năng; chỉ mô tả cái hệ thống đang làm. Việc chưa làm chỉ được nằm trong "Hạn chế và hướng phát triển".
4. Trung thực về dữ liệu: mức giá là dữ liệu tổng hợp (vietnammoi.vn 24/05/2025, thứ cấp); ranh giới vùng là QUY ƯỚC chia đều theo số mốc; mốc là tên bến/đường trong lộ trình, KHÔNG phải trạm dừng. Riêng 62-8 có thông báo chính thức. Chính sách hủy vé là chính sách riêng của phần mềm, chỉ THAM CHIẾU Thông tư 36/2024/TT-BGTVT (áp cho xe khách tuyến cố định, không áp cho xe buýt).
5. Sau khi sửa: đánh lại toàn bộ số sơ đồ/bảng, tìm toàn văn mọi câu nhắc số cũ ("Sơ đồ 2.x", "Bảng 2.x") và sửa theo số mới; cập nhật Mục lục, Danh mục sơ đồ, Danh mục hình, Danh mục bảng bằng Word COM (cập nhật toàn bộ field). Không xuất PDF.

## 2. Sơ đồ (draw.io) – làm trước, rồi chèn vào Word
Nguồn: `word/SmartBus - So do UML va ERD.drawio`. Sao lưu: `word/SmartBus - So do UML va ERD.backup_truoc_gia_vung_huy_ve_2026-12-08.drawio`.
Quy chuẩn: font Times New Roman 17.3, chữ không tràn khỏi hình, xuất PNG `--scale 3` (3×) + ghi pHYs 300 DPI. draw.io: `C:/Program Files/draw.io/draw.io.exe`.
Công cụ có sẵn: `word/tools/export_drawio.py` (bảng ánh xạ trang → file PNG, hàm ghi 300 DPI; thêm trang mới vào MAP), `word/tools/tach_erd_class.py` + `word/tools/erd.json`, `word/tools/cls.json` (sinh 4 trang ERD/Class tách đôi; có thể mở rộng dữ liệu json rồi chạy lại để sinh lại 4 trang, hoặc sửa trực tiếp trang).

### 2.1 ERD và Class (BẮT BUỘC)
Sửa 4 trang và xuất đè đúng 4 ảnh đang dùng trong Word:
| Trang draw.io | Ảnh | Bổ sung |
|---|---|---|
| `11a_ERD_NguoiDung_DonHang_Ve` | `word/diagrams/Hinh_ERD_1_NguoiDung_DonHang_Ve.png` | Thực thể `YeuCauHuyVe` (PK id; FK veId UNIQUE → Ve, nguoiDungId → NguoiDung, donHangId → DonHang, nguoiXuLyId → NguoiDung; các cột chính: soTienVe, phanTramHoan, soTienHoan, nganHang, tenChuTaiKhoan, soTaiKhoanMaHoa, soTaiKhoanCuoi, trangThai, taoLuc, xuLyLuc, maGiaoDichHoan). Quan hệ Ve 1 — 0..1 YeuCauHuyVe; NguoiDung 1 — 0..* YeuCauHuyVe; DonHang 1 — 0..* YeuCauHuyVe. |
| `11b_ERD_VanHanh_SoatVe` | `word/diagrams/Hinh_ERD_2_VanHanh_SoatVe.png` | `MocLoTrinh` (PK id, FK loTrinhId → LoTrinh, thuTu, tenDiem, vung; UNIQUE loTrinhId+thuTu) với LoTrinh 1 — 0..* MocLoTrinh. `MucGiaChang` (PK id, FK tuyenXeId → TuyenXe, bac, giaGoc, canCuChinhSach; UNIQUE tuyenXeId+bac) với TuyenXe 1 — 0..* MucGiaChang. |
| `10a_Class_NguoiDung_DonHang_Ve` | `word/diagrams/Hinh_Class_1_NguoiDung_DonHang_Ve.png` | Lớp `YeuCauHuyVe` (thuộc tính như trên; phương thức theo nghiệp vụ thật: tạo yêu cầu khi hủy, xác nhận đã hoàn, từ chối). Lớp `Ve`: thêm phương thức hủy/kiểm tra điều kiện hủy nếu phù hợp với code. Nếu lớp `GiaVe`/`ChiTietDonHang` có trên sơ đồ thì thêm `phanTramHoan` / các thuộc tính chặng. |
| `10b_Class_VanHanh_SoatVe` | `word/diagrams/Hinh_Class_2_VanHanh_SoatVe.png` | Lớp `MocLoTrinh`, `MucGiaChang` và liên kết với `TuyenXe` (và `LoTrinh` nếu có trên sơ đồ, nếu chưa có thì thêm lớp LoTrinh rút gọn). Phương thức tính vùng/tính giá chặng theo đúng logic trong `VeService`. |
Bội số phải khớp ràng buộc SQL thật. Giữ bố cục 2 cột, không để đường quan hệ đè chữ. Nếu sơ đồ quá cao, được chia thêm cột nhưng giữ chữ đọc được khi in rộng 15–16 cm.

### 2.2 Sơ đồ nghiệp vụ
- Sửa: `00_PhanRaChucNang` (thêm nhánh "Chọn chặng và tính giá theo vùng", "Hủy vé và yêu cầu hoàn tiền", "Xử lý yêu cầu hoàn tiền"), `01_UseCase_TongQuat` (UC mới: Hành khách "Chọn tuyến, chặng và mua vé" (include/extend với UC đặt vé hiện có), "Hủy vé và yêu cầu hoàn tiền"; Quản trị viên "Xử lý yêu cầu hoàn tiền", "Cấu hình tỷ lệ hoàn"), `04_Activity_MuaVe_KySo` và `14_Seq_MuaVe_KySo` (thêm bước chọn tuyến → chọn điểm lên/xuống → `GET gia-chang` → máy chủ tự tính lại giá khi tạo đơn; luồng ký số giữ nguyên).
- Tạo mới (trang mới, file PNG mới cùng quy chuẩn):
  - `33_Activity_HuyVe_HoanTien` → `Hinh_Activity_HuyVe_HoanTien.png`: hành khách chọn vé → kiểm tra điều kiện (chưa quét, trong 15 phút, phanTramHoan khác NULL, thực trả > 0) → nhập thông tin nhận tiền → xác nhận → thu hồi vé + tạo yêu cầu ChoHoanTien → admin chuyển khoản (DaHoanTien, bắt buộc mã giao dịch) hoặc từ chối (TuChoi, bắt buộc lý do).
  - `34_Seq_HuyVe_HoanTien` → `Hinh_Seq_HuyVe_HoanTien.png`: App ↔ API ↔ SQL Server ↔ Web Admin với đúng các API: `GET /api/Ve/dieu-kien-huy`, `POST /api/Ve/huy-ve` (transaction serializable, mã hóa STK AES-256-GCM, thu hồi vé, ghi NhatKyThuHoiVe, tạo YeuCauHuyVe), `GET /api/Ve/yeu-cau-hoan-tien-cua-toi`, `GET /api/Admin/yeu-cau-hoan-tien`, `GET /api/Admin/yeu-cau-hoan-tien/{id}`, `POST .../{id}/da-hoan`, `POST .../{id}/tu-choi`.
  - `35_LuuDo_TinhGiaTheoVung` → `LuuDo_05_TinhGiaTheoVung.png`: nhận giaVeId, loTrinhId, tuThuTu, denThuTu → kiểm tra vé lượt/tuyến/lộ trình còn hiệu lực/mốc thuộc lộ trình/tuThuTu < denThuTu → lấy N mức → vùng lên, vùng xuống → bậc = vùng xuống − vùng lên + 1 → giá gốc = mức bậc → miễn giảm theo tỷ lệ biểu giá → thực thu.

## 3. Đánh số sau khi sửa (bảng đối chiếu, áp dụng cho chú thích và mọi câu tham chiếu)
Sơ đồ:
| Mục | Cũ | Mới |
|---|---|---|
| 2.2.1–2.2.4 | 2.1–2.8 | giữ 2.1–2.8 (nội dung 2.1, 2.2, 2.5 thay ảnh) |
| 2.2.4 | — | **2.9** Hoạt động (Activity) quy trình hủy vé và yêu cầu hoàn tiền |
| 2.2.5 | 2.9–2.16 | 2.10–2.17 (2.12 = Sequence mua vé, thay ảnh) |
| 2.2.5 | — | **2.18** Tuần tự (Sequence) quy trình hủy vé và xử lý hoàn tiền |
| 2.3 | 2.17–2.21 | 2.19–2.23 |
| 2.3 | — | **2.24** Lưu đồ thuật toán tính giá vé lượt theo vùng |
| 2.4.1–2.4.2 | 2.22–2.25 | 2.25–2.28 (thay 4 ảnh) |
Bảng:
| Mục | Cũ | Mới |
|---|---|---|
| 2.2.3 | 2.1–2.9 | giữ (sửa nội dung Bảng 2.3 và 2.9) |
| 2.2.3 | — | **2.10** Đặc tả use case hủy vé và yêu cầu hoàn tiền; **2.11** Đặc tả use case xử lý yêu cầu hoàn tiền |
| 2.4.3 | 2.10–2.19 | 2.12–2.21 |
| 2.4.3 | — | **2.22** Cấu trúc bảng MocLoTrinh (ngay sau LoTrinhTramDung) |
| 2.4.3 | 2.20–2.27 | 2.23–2.30 (GiaVe = 2.30, thêm cột phanTramHoan) |
| 2.4.3 | — | **2.31** Cấu trúc bảng MucGiaChang (ngay sau GiaVe) |
| 2.4.3 | 2.28–2.34 | 2.32–2.38 (ChiTietDonHang = 2.33, thêm cột chặng; NhatKyThuHoiVe = 2.38) |
| 2.4.3 | — | **2.39** Cấu trúc bảng YeuCauHuyVe (ngay sau NhatKyThuHoiVe) |
| 2.4.3 | 2.35–2.39 | 2.40–2.44 |
| 2.6 | 2.40–2.43 | 2.45–2.48 |
| Chương 1, 3 | 1.x, 3.x | giữ |
Câu dẫn 2.4.3 ("từ Bảng 2.10 đến Bảng 2.39") sửa thành "từ Bảng 2.12 đến Bảng 2.44". Câu dẫn 2.4.2 ("Sơ đồ 2.24 … Sơ đồ 2.25") → 2.27, 2.28. Câu dẫn 2.6.3 ("Bảng 2.41") → 2.46. Câu dẫn 2.2.5 ("từ Sơ đồ 2.9 đến Sơ đồ 2.16") → "từ Sơ đồ 2.10 đến Sơ đồ 2.18". Rà toàn văn để không sót.

## 4. Nội dung chữ cần sửa/bổ sung
### Chương 1
- 1.1: thêm đoạn "Cách tính giá vé xe buýt tại TP.HCM": tuyến trợ giá bán đồng giá toàn tuyến (vd 5.000–7.000đ, HSSV 3.000đ); tuyến không trợ giá (chủ yếu kết nối vùng) bán nhiều mức theo phần lộ trình hoặc cự ly. Dẫn chứng chính thức: tuyến 62-8 (dưới 1/3 lộ trình 8.000đ, 1/3–2/3 12.000đ, trên 2/3 18.000đ – thông báo TTQLGTCC 14/11/2017), tuyến 72-1 (vé dưới ½ cự ly và vé suốt tuyến), tuyến 75 (dưới 32 km 20.000đ, từ 32 km 40.000đ – áp dụng từ 01/10/2025).
- Bảng 1.2, dòng "Tính giá theo chặng", cột SmartBus: đổi "Chưa hỗ trợ (áp mức giá cao nhất…)" thành mô tả đúng: hỗ trợ giá theo vùng cho vé lượt tuyến không trợ giá có từ 2 mức giá; hành khách chọn điểm lên, điểm xuống; vùng chia đều theo thứ tự mốc lộ trình.

### 2.1 Phân tích yêu cầu
Thêm yêu cầu chức năng: (1) chọn tuyến, chiều, điểm lên – điểm xuống và xem giá tạm tính; máy chủ tự tính lại giá khi tạo đơn; (2) hủy vé và gửi yêu cầu hoàn tiền; (3) quản trị viên cấu hình tỷ lệ hoàn theo biểu giá và xử lý yêu cầu hoàn tiền. Yêu cầu phi chức năng: số tài khoản ngân hàng mã hóa AES-256-GCM, chỉ hiển thị 4 số cuối.

### 2.2.3 Đặc tả Use Case
- Bảng 2.3 (mua vé): thêm bước chọn tuyến → chi tiết tuyến → chọn chặng (nếu tuyến có giá vùng); luồng thay thế: tuyến chỉ 1 mức (61-7, 70-5) hoặc tuyến vòng du lịch (DL03, DL04) bán giá toàn tuyến; mốc xuống phải sau mốc lên.
- Bảng 2.9 (quản lý chính sách giá vé tuyến): thêm cấu hình "% hoàn khi hủy" (để trống = không cho hủy).
- Bảng 2.10 mới (hủy vé và yêu cầu hoàn tiền): tác nhân Hành khách; tiền điều kiện vé HoatDong, còn hạn, chưa có lượt đi hợp lệ, ≤ 15 phút từ lúc phát hành, biểu giá có phanTramHoan, thực trả > 0; luồng chính; luồng ngoại lệ (quá hạn, đã quét, NULL, đã có yêu cầu → 409); hậu điều kiện vé ThuHoi, yêu cầu ChoHoanTien.
- Bảng 2.11 mới (xử lý yêu cầu hoàn tiền): tác nhân Quản trị viên; xem danh sách (STK che), xem chi tiết (STK đầy đủ chỉ khi ChoHoanTien), Đã chuyển khoản (bắt buộc mã giao dịch) / Từ chối (bắt buộc lý do); vé vẫn ThuHoi khi từ chối.

### 2.3 Thuật toán
Thêm phần "Thuật toán tính giá vé lượt theo vùng" trước Sơ đồ 2.24 mới: công thức `vung_i = 1 + ⌊(i − 1)(N − 1)/(M − 1) + 0,5⌋`, bậc = vùng xuống − vùng lên + 1, cùng vùng = mức thấp nhất, suốt tuyến = mức cao nhất; ví dụ 62-8 hoặc một tuyến trong DB (lấy số mốc và mức thật từ `context/GIA_VE_THEO_CHANG_2026-12-08.md`); miễn giảm theo tỷ lệ biểu giá toàn tuyến; máy chủ là nơi tính giá cuối cùng.

### 2.4.3 Cấu trúc bảng
- Bảng GiaVe: thêm `phanTramHoan decimal(5,2) NULL` – tỷ lệ hoàn khi hủy, NULL = không cho hủy, CHECK 0–100.
- Bảng ChiTietDonHang: thêm `loTrinhId` (FK LoTrinh, NULL), `tuThuTu`, `denThuTu` (smallint, NULL – thứ tự mốc), `tenTramLen`, `tenTramXuong` (nvarchar(200), NULL – tên điểm lưu tại thời điểm mua), `soVungDiQua` (tinyint, NULL); ràng buộc `CK_ChiTietDonHang_chang`. Lấy đúng kiểu và mô tả ràng buộc từ script 10.
- Bảng mới MocLoTrinh, MucGiaChang, YeuCauHuyVe: đủ cột, kiểu, PK/FK/UNIQUE/CHECK theo script 10, 11.

### 2.6
- 2.6.1 Bảng 2.45 (cũ 2.40): thêm dòng "Vé bị hủy sau khi thiết bị đã tải gói" – cách xử lý hiện tại: thiết bị ngoại tuyến vẫn có thể chấp nhận; khi đồng bộ máy chủ đánh dấu `STALE_REVOCATION`. KHÔNG sửa các dòng khác.
- 2.6.4 Bảng 2.47 (cũ 2.42): thêm dòng "Số tài khoản ngân hàng nhận hoàn tiền" – dữ liệu tài chính – lưu AES-256-GCM (`soTaiKhoanMaHoa`) + 4 số cuối; danh sách chỉ hiện `****` + 4 số; chỉ API chi tiết của quản trị viên giải mã khi yêu cầu đang chờ, phản hồi `Cache-Control: no-store`. Thêm dòng tên chủ tài khoản, SĐT liên hệ nếu bảng đang phân loại theo từng trường.
- 2.6.5 Bảng 2.48 (cũ 2.43): sửa ghi chú dòng 24 tuyến tính phí (bỏ "lấy mức cao nhất do chưa tính giá theo chặng"); thêm dòng "Mốc lộ trình và mức giá theo vùng của 24 tuyến tính phí": nguồn `word/xe_buyt_tphcm_2025.xlsx` tổng hợp từ vietnammoi.vn 24/05/2025 (62-8 đối chiếu thông báo TTQLGTCC 14/11/2017); loại dữ liệu: mức giá – thực tế (thứ cấp), vùng – quy ước; ghi chú: mốc là tên bến/đường, không phải trạm dừng; bỏ mức 7.000đ ở 60-1, 60-3, 60-5, 60-7; DL03, DL04, 61-7, 70-5 giữ đồng giá; 60-2 chỉ 4 mốc nên vùng 1, 2, 4, 5.
- Thêm một đoạn ngắn (vị trí hợp lý ở 2.6 hoặc 2.2.3) "Chính sách hủy vé và hoàn tiền": chỉ vé chưa sử dụng, trong 15 phút từ lúc phát hành, số tiền hoàn = phanTramHoan × số tiền thực trả của vé (sau miễn giảm, đã gồm giá vùng), làm tròn đồng; mặc định 90% cho vé lượt và vé tháng có thực thu > 0; tham chiếu Thông tư 36/2024/TT-BGTVT khoản 4 Điều 14 (xe khách tuyến cố định: ≥ 2 giờ trước giờ chạy hoàn tối thiểu 90%, ≥ 1 giờ hoàn tối thiểu 70%) và giải thích vì sao SmartBus dùng mốc từ lúc phát hành (vé xe buýt không gắn giờ khởi hành).

### Chương 3
- 3.2: thêm mô tả 2 chức năng (màn chi tiết tuyến chọn chặng; hủy vé, theo dõi hoàn tiền; trang Admin "Yêu cầu hoàn tiền", ô "% hoàn khi hủy"). KHÔNG chèn ảnh giả. Để chỗ chèn ảnh bằng một dòng ghi chú màu đỏ "[Chèn ảnh: ...]" và liệt kê lại trong báo cáo cuối để người dùng tự chụp.
- 3.3, Bảng 3.1: chạy lại `cd Server.Tests && dotnet test -c Release` và ghi đúng số liệu thật; thêm nhóm kiểm thử giá theo vùng (`GiaVeTheoChangTests`) và hủy vé – hoàn tiền (`HuyVeHoanTienTests`), Admin `npm test`. Không ghi "đạt toàn bộ" nếu còn test lỗi; nếu Bảng 3.1 ghi tổng số thì ghi đúng tổng và số đạt.

### Kết luận và hướng phát triển
- Đoạn kết quả đạt được: thêm giá vé theo vùng và hủy vé – hoàn tiền.
- Đoạn "Hạn chế và hướng phát triển" (đoạn bắt đầu "Ngoài ra, phiên bản hiện tại còn một số giới hạn…"): bỏ cụm "giá vé 24 tuyến tính phí lấy mức cao nhất toàn tuyến do chưa hỗ trợ tính giá theo chặng"; thay bằng: ranh giới vùng là quy ước chia đều theo số mốc do nguồn chưa công bố ranh giới chặng và cự ly từng điểm dừng; hoàn tiền do quản trị viên chuyển khoản thủ công, chưa nối API hoàn tiền của cổng thanh toán. Giữ các ý còn lại.

### Tài liệu tham khảo (thêm, đúng định dạng danh mục hiện có, đánh số tiếp)
- Minh Thư, "Lịch trình các tuyến xe buýt TPHCM mới nhất 2025: Thời gian, giá vé, lộ trình chi tiết", vietnammoi.vn, 24/05/2025. https://vietnammoi.vn/lich-trinh-cac-tuyen-xe-buyt-tphcm-moi-nhat-2025-thoi-gian-gia-ve-lo-trinh-chi-tiet-202552415731119.htm (nếu đã có trong danh mục thì dùng lại số cũ).
- Trung tâm Quản lý giao thông công cộng TP.HCM, "Thay xe và điều chỉnh giá vé trên tuyến xe buýt số 62-8", 14/11/2017. http://buyttphcm.com.vn/Home/ArtMID/546/ArticleID/3811/Thay-xe-v224-%C4%91i%E1%BB%81u-ch%E1%BB%89nh-gi225-v233-tr234n-tuy%E1%BA%BFn-xe-bu253t-s%E1%BB%91-62-8
- Trung tâm Quản lý giao thông công cộng TP.HCM, "Cập nhật giá vé trên tuyến 75 Sài Gòn – Cần Giờ từ ngày 01/10/2025", 30/09/2025. http://buyttphcm.com.vn/Tin-t%E1%BB%A9c-%C4%90o%C3%A0n-th%E1%BB%83/ArtMID/6773/ArticleID/4620/C%E1%BA%ADp-nh%E1%BA%ADt-gi225-v233-tr234n-tuy%E1%BA%BFn-75-S224i-G242n-C%E1%BA%A7n-Gi%E1%BB%9D-t%E1%BB%AB-ng224y-01102025
- Bộ Giao thông vận tải, Thông tư số 36/2024/TT-BGTVT ngày 15/11/2024 quy định về tổ chức, quản lý hoạt động vận tải bằng xe ô tô… (khoản 4 Điều 14).
Trích dẫn số tài liệu tương ứng tại các đoạn mới.

## 5. Kiểm tra trước khi báo xong
- Mở lại docx: số sơ đồ 2.1–2.28 liên tục, bảng 2.1–2.48 liên tục, không còn câu nhắc số cũ, không còn đoạn chú thích rỗng, ảnh và chú thích cùng trang.
- Tìm toàn văn "cao nhất toàn tuyến", "chưa hỗ trợ tính giá theo chặng", "đề xuất" và báo lại từng chỗ còn lại (nếu có) kèm lý do giữ.
- Xem trực quan 8 ảnh sơ đồ mới/đã sửa (đọc file PNG) để chắc chữ không tràn/đè.

## 6. Không được làm
- Không xuất PDF, không commit, không push, không sửa code/SQL.
- Không revert thay đổi chưa commit khác; không xóa trang draw.io cũ.
- Không sửa các dòng Bảng 2.40 (mới 2.45) và Bảng 2.42 (mới 2.47) ngoài dòng được giao.

## 7. Báo lại
- Bảng thay đổi: nội dung – vị trí (mục, số sơ đồ/bảng mới) – số trang Word (lấy bằng Word COM sau khi cập nhật field).
- Danh sách ảnh PNG đã sửa/tạo mới và trang draw.io tương ứng.
- Danh sách chỗ cần người dùng chụp ảnh giao diện.
- Ghi chú vào `context/THAY_DOI_WORD_GIA_VUNG_HUY_VE_2026-12-08.md` (trước/sau cho từng đoạn chữ đã sửa).
