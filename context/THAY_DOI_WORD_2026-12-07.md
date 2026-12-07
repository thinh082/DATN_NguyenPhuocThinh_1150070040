# Chi tiết thay đổi file Word báo cáo (07/12/2026, bản 2)

File đã sửa: `word/NopBai_DATN_1150070040/NguyenPhuocThinh_1150070040_BaoCaoDATN.docx`
Bản trước khi sửa: `word/NopBai_DATN_1150070040/NguyenPhuocThinh_1150070040_BaoCaoDATN.backup_truoc_bo_sung_ly_thuyet_2026-12-07.docx`
Số trang là số in ở chân trang, lấy từ PDF Word xuất sau khi sửa. Không tính phần Mục lục / Danh mục (Word tự cập nhật).

Bản 2: bỏ toàn bộ cột/câu "đề xuất" ở mục 2.6; bảng chỉ ghi cách hệ thống xử lý. Các dòng mà code hiện chưa làm được đánh dấu ⚠ ở bảng dưới, PHẢI sửa code trước khi bảo vệ (xem `GOP_Y_HOI_DONG_2026-12-07.md`, phần "Việc code bắt buộc").

## Tóm tắt theo ý góp ý

| Ý góp ý | Nội dung sửa | Trang |
| --- | --- | --- |
| 1. Tổng quan nghiên cứu liên quan | Đoạn "Các hệ thống và nghiên cứu liên quan" | 4 |
| | Bảng 1.2 | 5 |
| | Đoạn "Đóng góp riêng của đề tài" | 6 |
| 2. Tham số TOTP, phân biệt 4 mục tiêu bảo vệ | Đoạn "Cơ sở lựa chọn các tham số TOTP" | 7 |
| | Bảng 1.3 | 8 |
| 4. Cập nhật gói soát vé giữa phiên | 2.6.1 + Bảng 2.40 (⚠ dòng mua vé sau tải gói, vé bị khóa, thiết bị bị mất, đổi ca) | 49 |
| 5. Xác thực định danh | 2.6.2 (mô tả luồng hiện tại) | 50 |
| 6. Đánh giá bảo mật, quản lý khóa | 2.6.3 + Bảng 2.41 | 50 |
| 7. Bảo vệ dữ liệu cá nhân | 2.6.4 + Bảng 2.42 (⚠ dòng Số CCCD, Số điện thoại) | 52 |
| | Đoạn "Kiểm soát chức năng tra cứu khẩn cấp" | 53 |
| 9. Chất lượng dữ liệu vận hành | 2.6.5 + Bảng 2.43 | 53 |
| 12. Thống nhất 300 ms / 500 ms | Bảng 2.4 | 17 |
| 13. Từ viết tắt, bảng biểu | Danh mục từ viết tắt | trang 15 file PDF |
| | Chú thích Bảng 3.1, 3.2 vào danh mục | 70 |
| (kèm theo) | Kết luận: bỏ cụm "chưa có chức năng làm mới gói soát vé giữa phiên", thêm câu dẫn tới mục 2.6 | 72 |
| (kèm theo) | Tài liệu tham khảo [13]–[21] | 74 |

---

## Thay đổi 1 – SỬA – Danh mục từ viết tắt
Trang bắt đầu: **trang 15 của file PDF (phần đầu, chưa đánh số)**
Vị trí: ngay sau đoạn bắt đầu bằng “DANH MỤC TỪ VIẾT TẮT…”

**TRƯỚC:**

| Từ viết tắt | Diễn giải |
| --- | --- |
| API | Giao diện lập trình ứng dụng |
| ECDSA | Thuật toán chữ ký số trên đường cong elliptic |
| ERD | Sơ đồ thực thể – liên kết |
| HMAC | Mã xác thực thông điệp dựa trên hàm băm |
| QR | Mã phản hồi nhanh |
| TOTP | Mật khẩu dùng một lần theo thời gian |
| UML | Ngôn ngữ mô hình hóa thống nhất |

**SAU:** (thêm 14 mục, sắp theo bảng chữ cái)

| Từ viết tắt | Diễn giải |
| --- | --- |
| AES-GCM | Chuẩn mã hóa nâng cao, chế độ Galois/Counter |
| API | Giao diện lập trình ứng dụng |
| CCCD | Căn cước công dân |
| CSDL | Cơ sở dữ liệu |
| ECDSA | Thuật toán chữ ký số trên đường cong elliptic |
| ERD | Sơ đồ thực thể – liên kết |
| FIPS | Tiêu chuẩn xử lý thông tin liên bang Hoa Kỳ |
| HKDF | Hàm phái sinh khóa dựa trên HMAC |
| HMAC | Mã xác thực thông điệp dựa trên hàm băm |
| HSM | Mô-đun bảo mật phần cứng |
| JWT | Mã thông báo truy cập dạng JSON |
| NFC | Giao tiếp trường gần |
| NQ-HĐND | Nghị quyết Hội đồng nhân dân |
| QR | Mã phản hồi nhanh |
| REST | Kiến trúc truyền trạng thái đại diện |
| RFC | Tài liệu tiêu chuẩn kỹ thuật của IETF |
| SHA-256 | Hàm băm an toàn 256 bit |
| SĐT | Số điện thoại |
| TOTP | Mật khẩu dùng một lần theo thời gian |
| TP.HCM | Thành phố Hồ Chí Minh |
| UML | Ngôn ngữ mô hình hóa thống nhất |

## Thay đổi 2 – THÊM MỚI (mục: 1.1. Tổng quan về bài toán quản lý và kiểm soát vé giao thông công cộng)
Trang bắt đầu: **4**
Vị trí: ngay sau đoạn bắt đầu bằng “Bối cảnh chính sách và định vị của đề tài. Nghị quyết 09/2026/NQ-HĐND hỗ trợ 100…”

**Nội dung thêm:**

Các hệ thống và nghiên cứu liên quan. Các giải pháp vé điện tử hiện nay có thể chia thành ba hướng tiếp cận chính. Hướng thứ nhất là thẻ vé gắn chip và thẻ ảo liên thông, tiêu biểu là hệ thống vé điện tử liên thông đa phương thức của Hà Nội chính thức vận hành từ ngày 25/06/2026. Hành khách có thể dùng thẻ giao thông, thẻ ảo, thẻ ngân hàng hoặc mã QR của ví điện tử; người từ 60 tuổi trở lên chỉ cần căn cước công dân để hệ thống tự nhận diện; vé lượt được tính theo quãng đường thực tế bằng hai lần chạm thẻ khi lên và xuống xe [13]. Hướng này cho trải nghiệm tốt và hỗ trợ tính giá theo chặng nhưng cần đầu đọc chuyên dụng trên từng phương tiện và kết nối thường xuyên với cơ sở dữ liệu trung tâm.

Hướng thứ hai là vé di động hiển thị trên điện thoại dưới dạng mã vạch được bảo vệ bằng mật mã. Nền tảng Justride của Masabi sử dụng mã vạch được bảo vệ bằng mật mã bất đối xứng và thay đổi sau mỗi 1–5 giây để chống chụp màn hình [14]; hệ thống được thiết kế với giả định điện thoại có thể bị mất và vùng phủ sóng không được bảo đảm, nên vé được kích hoạt và sử dụng mà không cần kết nối mạng [15]. Tài liệu đào tạo tiêu chuẩn ITS của Bộ Giao thông Hoa Kỳ cũng mô tả mô hình chung trong đó mã vé hiển thị trên điện thoại được đọc bởi đầu đọc trên xe hoặc tại cổng kiểm soát [6].

Hướng thứ ba là mô hình "bảo mật trong dữ liệu" (Security in Data) của vé đường sắt châu Âu. Theo tài liệu kỹ thuật của Cơ quan Đường sắt Liên minh châu Âu, dữ liệu vé không cần giữ bí mật nên không được mã hóa mà được "niêm phong" bằng chữ ký số bất đối xứng; đơn vị soát vé kiểm tra được tính hợp lệ của vé nhưng không có quyền tạo ra phần tử bảo mật [16]. Đây cũng là nguyên lý SmartBus áp dụng: máy soát vé chỉ giữ khóa công khai để kiểm tra chữ ký. Bảng 1.2 tóm tắt sự khác biệt giữa SmartBus và các hướng tiếp cận trên.

*Bảng 1.2: So sánh SmartBus với các hệ thống vé điện tử liên quan*

| Tiêu chí | Thẻ chip, thẻ ảo liên thông (Hà Nội) [13] | Vé di động mã vạch động (Masabi Justride) [14], [15] | SmartBus (đề tài) |
| --- | --- | --- | --- |
| Phương tiện xác thực | Thẻ chip, thẻ ảo, thẻ ngân hàng, QR ví điện tử, CCCD gắn chip | Mã vạch động trên ứng dụng di động | Mã QR động trên ứng dụng di động |
| Chống giả mạo vé | Bảo mật của thẻ chip và hệ thống trung tâm | Mật mã bất đối xứng | Chữ ký số ECDSA P-256 trên dữ liệu vé |
| Chống chụp màn hình, phát lại | Không áp dụng với thẻ vật lý | Mã đổi sau mỗi 1–5 giây | TOTP 8 chữ số đổi sau mỗi 30 giây, chặn chụp màn hình |
| Soát vé khi mất mạng | Dựa vào liên kết dữ liệu định danh theo thời gian thực | Có, vé dùng được khi không có mạng | Có, theo gói dữ liệu từng phiên, mã hóa SQLCipher, đồng bộ sau |
| Thiết bị soát vé | Đầu đọc, cổng kiểm soát chuyên dụng | Đầu đọc mã vạch | Điện thoại Android phổ thông |
| Tính giá theo chặng | Có (chạm thẻ khi lên và xuống) | Không đề cập trong nguồn tham khảo | Chưa hỗ trợ (áp mức giá cao nhất toàn tuyến) |
| Chính sách NQ 09/2026 TP.HCM | Không thuộc phạm vi | Không thuộc phạm vi | Thẻ đi xe miễn phí 134 tuyến, một lượt mỗi chuyến |

Đóng góp riêng của đề tài. SmartBus không đề xuất thuật toán mật mã mới mà đóng góp ở cách kết hợp các kỹ thuật chuẩn vào một bài toán cụ thể của TP.HCM: (1) kết hợp chữ ký số ECDSA P-256 để chống giả mạo với mã TOTP gắn riêng từng vé để chống phát lại trong cùng một chuỗi QR, cho phép xác thực đầy đủ trên điện thoại Android phổ thông thay vì đầu đọc chuyên dụng; (2) mô hình soát vé ngoại tuyến theo gói dữ liệu của từng phiên và chuyến xe, lưu trong kho SQLCipher, kèm đồng bộ lũy đẳng và phát hiện quét trùng giữa nhiều thiết bị tại máy chủ; (3) mô hình hóa nghiệp vụ theo Nghị quyết 09/2026/NQ-HĐND với thẻ đi xe miễn phí 0 đồng giới hạn một lượt mỗi chuyến trên 134 tuyến, tách biệt với 24 tuyến tính phí; (4) mã QR cố định dán trên xe để nhận diện tuyến, chuyến và mua vé nhanh. So với các hệ thống thương mại, đề tài còn giới hạn ở việc chưa tính giá theo chặng, chưa tích hợp định danh điện tử và thanh toán thật, và chỉ phát hiện chứ chưa chặn tức thời việc quét trùng khi nhiều thiết bị cùng mất mạng.

## Thay đổi 3 – THÊM MỚI (mục: 1.3. Thuật toán mã một lần theo thời gian thực TOTP và Dynamic QR Code)
Trang bắt đầu: **7**
Vị trí: ngay sau đoạn bắt đầu bằng “Ứng dụng tự động làm mới mã TOTP 8 chữ số sau mỗi 30 giây, đồng thời bật cờ chặn…”

**Nội dung thêm:**

Cơ sở lựa chọn các tham số TOTP. Thứ nhất, về độ dài mã: với mã d chữ số, xác suất đoán đúng ở mỗi lần thử là 10^-d [17]. Mã 6 chữ số cho xác suất 10^-6, mã 8 chữ số giảm xuống 10^-8, tức khó đoán hơn 100 lần. Vì mã không phải nhập tay mà được đọc qua QR, việc tăng từ 6 lên 8 chữ số chỉ làm chuỗi QR dài thêm 2 ký tự và không ảnh hưởng đến trải nghiệm. Do máy soát vé chấp nhận 3 bước thời gian liền kề, người có ảnh chụp cũ của một vé hợp lệ nhưng không có bí mật TOTP chỉ có xác suất khoảng 3 × 10^-8 đoán đúng mã ở mỗi lần quét.

Thứ hai, về chu kỳ 30 giây: RFC 6238 khuyến nghị bước thời gian mặc định 30 giây như điểm cân bằng giữa an toàn và khả năng sử dụng [3]. Với SmartBus, ảnh chụp màn hình hoặc mã được chuyển tiếp chỉ còn giá trị trong thời gian ngắn, đủ để hạn chế việc chia sẻ vé, trong khi hành khách vẫn đủ thời gian mở ví, đưa mã và nhân viên quét mà mã không đổi giữa chừng. Chu kỳ ngắn hơn, chẳng hạn 1–5 giây như Justride [14], tăng độ an toàn nhưng đòi hỏi đồng hồ của điện thoại hành khách và máy soát vé ngoại tuyến phải khớp nhau chặt chẽ hơn, trong khi máy soát vé không thể hiệu chỉnh giờ qua mạng khi mất kết nối.

Thứ ba, về dung sai thời gian: RFC 6238 khuyến nghị chỉ cho phép tối đa một bước lệch để bù độ trễ truyền và độ lệch đồng hồ [3]. SmartBus chấp nhận các bước T − 1, T và T + 1, tương ứng độ lệch đồng hồ khoảng ±30 giây giữa hai thiết bị; vì vậy một mã có hiệu lực tối đa khoảng 90 giây. Trong cửa sổ này, việc dùng lại cùng một mã bị chặn bằng ràng buộc ghi nhận lượt đi theo bước thời gian. Ngoài dung sai TOTP, khi đồng bộ, máy chủ chấp nhận thời điểm quét lệch tối đa 5 phút so với thời điểm tạo gói và giờ máy chủ để bù sai lệch đồng hồ của thiết bị soát vé.

Phân biệt các mục tiêu bảo vệ. Bốn mục tiêu bảo vệ vé thường bị gộp chung nhưng cần cơ chế khác nhau. Bảng 1.3 phân biệt mối đe dọa, cơ chế tương ứng trong SmartBus và giới hạn còn lại của từng mục tiêu.

*Bảng 1.3: Phân biệt các mục tiêu bảo vệ vé và cơ chế tương ứng trong SmartBus*

| Mục tiêu | Mối đe dọa | Cơ chế trong SmartBus | Giới hạn còn lại |
| --- | --- | --- | --- |
| Chống giả mạo vé | Tạo vé giả hoặc sửa thông tin vé (loại vé, tuyến, thời hạn) | Chữ ký ECDSA P-256 trên dữ liệu vé. Máy soát vé chỉ có khóa công khai nên kiểm tra được nhưng không tạo được vé. | Phụ thuộc vào việc giữ bí mật khóa riêng trên máy chủ (mục 2.6.3). |
| Chống phát lại mã QR | Chụp màn hình, quay video rồi gửi mã cho người khác dùng | TOTP HMAC-SHA256 8 chữ số đổi sau 30 giây, bí mật riêng từng vé phái sinh bằng HKDF-SHA256; chặn chụp màn hình bằng FLAG_SECURE. | Trong cửa sổ khoảng 90 giây, mã vẫn có thể bị chuyển tiếp trực tiếp (ví dụ chia sẻ màn hình theo thời gian thực). |
| Chống sử dụng vé nhiều lần | Dùng một vé lượt nhiều lần, quét lại thẻ miễn phí trên cùng chuyến | Bảng LuotDi: vé lượt chỉ có một lượt hợp lệ (chỉ mục duy nhất UX_LuotDi_veLuot); vé tháng không trùng bước thời gian (UX_LuotDi_totp); thẻ miễn phí một lượt mỗi chuyến. | Khi nhiều thiết bị cùng mất mạng, việc dùng trùng chỉ được phát hiện sau khi đồng bộ và sinh cảnh báo gian lận. |
| Xác thực danh tính người xuất trình | Người khác dùng điện thoại hoặc tài khoản của chủ vé, nhất là vé ưu tiên và thẻ miễn phí | Vé gắn với tài khoản; tra cứu khẩn cấp hiển thị họ tên, số CCCD và số điện thoại đã che một phần để nhân viên đối chiếu giấy tờ. | Mã QR chứng minh quyền đi xe, không chứng minh danh tính; chưa có ảnh chân dung hay sinh trắc học khi soát vé (mục 2.6.2). |

Như vậy, ba mục tiêu đầu được bảo đảm bằng cơ chế mật mã và ràng buộc dữ liệu, còn mục tiêu thứ tư dựa vào việc nhân viên đối chiếu thông tin hành khách. Quy trình xác thực định danh được trình bày tại mục 2.6.2.

## Thay đổi 4 – SỬA 1 ô trong Bảng 2.4 (Đặc tả use case soát vé ngoại tuyến bằng mã QR động), dòng "Yêu cầu nghiệp vụ"
Trang bắt đầu: **17**

**TRƯỚC:** NFR-SOATVE-01: Tổng thời gian giải mã và xác thực một lượt quét ngoại tuyến **< 300 mili-giây**.

**SAU:** NFR-SOATVE-01: Tổng thời gian giải mã và xác thực một lượt quét ngoại tuyến **dưới 0,5 giây (500 mili-giây)**.

Các chỗ khác vốn đã ghi 0,5 giây (mục 2.1, Bảng 2.8, đoạn cuối mục 3.3) nên giữ nguyên.

## Thay đổi 5 – THÊM MỚI (mục: 2.6. Phân tích an toàn, quản lý khóa và bảo vệ dữ liệu)
Trang bắt đầu: **49**
Vị trí: ngay sau đoạn bắt đầu bằng “Hình 2.5. Phác thảo giao diện Soát vé nhân viên…”

**Nội dung thêm:**

**[Heading 2] 2.6. Phân tích an toàn, quản lý khóa và bảo vệ dữ liệu**

Mục này trình bày cách hệ thống xử lý các tình huống phát sinh trong phiên soát vé, quy trình xác thực định danh hành khách, cách quản lý khóa mật mã, cách bảo vệ dữ liệu cá nhân và nguồn gốc dữ liệu vận hành.

**[Heading 3] 2.6.1. Cập nhật gói dữ liệu soát vé và xử lý tình huống trong phiên**

Khi nhân viên mở phiên soát vé cho một chuyến xe, thiết bị tải gói kiểm tra gồm danh sách vé còn hạn áp dụng cho tuyến của chuyến, dữ liệu vé đã ký, khóa công khai, bí mật TOTP, trạng thái vé và danh sách lượt đã sử dụng. Gói có hạn 24 giờ, được lưu trong kho SQLite mã hóa SQLCipher, và máy chủ ghi lại danh sách vé hợp lệ tại thời điểm tạo gói (bảng GoiSoatVe). Khi đồng bộ, máy chủ không tin kết quả của thiết bị mà xác minh lại chữ ký, mã TOTP, trạng thái vé và việc vé có nằm trong gói hay không. Bảng 2.40 trình bày cách hệ thống xử lý các tình huống phát sinh giữa phiên.

*Bảng 2.40: Xử lý các tình huống cập nhật gói dữ liệu soát vé*

| Tình huống | Cách xử lý |
| --- | --- |
| Hành khách mua vé sau thời điểm tải gói | Vé chưa có trong gói nên thiết bị báo KHONG_CO_DU_LIEU. Khi có mạng, nhân viên chọn "Cập nhật gói" để tải lại gói của phiên đang mở; vé mới được bổ sung mà không phải kết thúc phiên. |
| Vé bị khóa hoặc thu hồi sau khi tải gói | Thiết bị kiểm tra trạng thái vé trong gói và từ chối vé bị khóa với mã VE_BI_KHOA. Trạng thái mới nhất được cập nhật mỗi khi nhân viên chọn "Cập nhật gói". Nếu thiết bị đã chấp nhận vé trước khi cập nhật, khi đồng bộ máy chủ ghi nhận lượt đi kèm mã STALE_REVOCATION để quản trị viên xử lý. |
| Gói dữ liệu hết hạn | Thiết bị từ chối với mã GOI_HET_HAN. Máy chủ từ chối lượt quét có thời điểm sau hạn gói. |
| Thiết bị bị mất | Kho dữ liệu được mã hóa SQLCipher bằng khóa ngẫu nhiên 32 byte lưu trong SecureStore (Android Keystore) [21]. Quản trị viên khóa thiết bị trên Web quản trị: phiên đang mở của thiết bị tự kết thúc và máy chủ từ chối dữ liệu đồng bộ gửi từ thiết bị đã khóa. Gói tự hết hạn sau tối đa 24 giờ. |
| Nhân viên đổi ca | Mỗi phiên gắn với một nhân viên, một thiết bị và một chuyến. Nhân viên cũ kết thúc phiên, gói bị xóa khỏi thiết bị; các lượt quét chưa đồng bộ vẫn được giữ lại để gửi sau. Nhân viên mới đăng nhập, mở phiên và tải gói mới. Máy chủ chỉ nhận dữ liệu đồng bộ của phiên thuộc đúng tài khoản và chỉ nhận lượt quét có thời điểm trước khi phiên kết thúc. |

**[Heading 3] 2.6.2. Xác thực định danh hành khách**

Hành khách cập nhật số CCCD và địa chỉ hành chính, sau đó chọn một phương thức xác thực định danh: tải ảnh mặt trước CCCD làm minh chứng, hoặc VNeID, thẻ ngân hàng, ví điện tử (ở mức mô phỏng). Minh chứng được lưu trữ có kiểm soát quyền truy cập (mục 2.6.4); hệ thống ghi nhận phương thức và thời điểm xác thực, sau đó cấp thẻ đi xe miễn phí cho hành khách đủ điều kiện. Nếu hành khách thay đổi số CCCD, trạng thái xác thực bị hủy và phải xác thực lại. Đối với chính sách ưu tiên, hồ sơ đối tượng ưu tiên kèm tệp minh chứng phải được quản trị viên duyệt trước khi áp dụng mức giá ưu đãi. Khi soát vé, vé và thẻ gắn với tài khoản hành khách; trong trường hợp cần đối chiếu, nhân viên dùng chức năng tra cứu khẩn cấp để xem họ tên, số CCCD và số điện thoại đã che một phần.

**[Heading 3] 2.6.3. Đánh giá an toàn và quản lý khóa mật mã**

Bảng 2.41 tổng hợp rủi ro khi bị lộ và cách lưu trữ, bảo vệ của từng thành phần bí mật trong hệ thống. Khi thay khóa ký, khóa cũ ngừng được dùng để tạo chữ ký mới nhưng vẫn được dùng để kiểm tra các vé đã phát hành; NIST SP 800-57 cho phép khóa kiểm tra chữ ký có thời gian sử dụng dài hơn khóa dùng để ký [18].

*Bảng 2.41: Đánh giá an toàn các thành phần bí mật của hệ thống*

| Thành phần | Rủi ro khi bị lộ | Cách lưu trữ và bảo vệ |
| --- | --- | --- |
| Khóa riêng ECDSA P-256 | Kẻ tấn công tạo được vé giả có chữ ký hợp lệ. | Chỉ có ở máy chủ, nạp từ kho bí mật cấu hình (.NET user-secrets), không lưu trong CSDL. Bảng KhoaKySo chỉ lưu khóa công khai, thời hạn và trạng thái. Khi nạp, máy chủ kiểm tra khóa riêng khớp với khóa công khai đã đăng ký. Khi thay khóa, công cụ SetupKhoa đăng ký khóa mới ở trạng thái DangDung và chuyển khóa cũ sang NgungKy; mỗi vé lưu khóa đã ký nên vé cũ vẫn kiểm tra được. |
| Khóa gốc và bí mật TOTP | Lộ bí mật một vé chỉ ảnh hưởng vé đó. Lộ khóa mã hóa AES cho phép giải mã bí mật của mọi vé. | Khóa gốc 32 byte nằm trong kho bí mật của máy chủ. Bí mật của từng vé được phái sinh bằng HKDF-SHA256 với salt ngẫu nhiên 16 byte và ngữ cảnh gắn mã vé, rồi lưu trong CSDL dưới dạng mã hóa AES-256-GCM. |
| Khóa SQLCipher trên thiết bị soát vé | Thiết bị bị root hoặc bị chiếm quyền khi ứng dụng đang mở có thể đọc được gói. | Khóa ngẫu nhiên 32 byte sinh trên thiết bị, lưu bằng SecureStore (mã hóa bởi Android Keystore) [21]. Gói chỉ gồm vé của một tuyến, hạn tối đa 24 giờ và bị xóa khỏi thiết bị khi kết thúc phiên. |
| Gói dữ liệu ngoại tuyến | Gói không chứa chữ ký của vé (chữ ký chỉ có trong ví hành khách) nên không thể tự tạo QR cho vé chưa từng quét. Tuy nhiên, thiết bị độc hại đã quét QR của một vé có thể tạo lại mã hợp lệ cho vé đó đến khi gói hết hạn. | Chỉ tải được qua API yêu cầu đăng nhập với vai trò nhân viên soát vé, phản hồi không lưu đệm (no-store), lưu trong kho SQLCipher. |
| Nhật ký lượt quét trên thiết bị | Thiết bị bị chiếm quyền có thể xóa sự kiện chưa gửi (mất lượt đi) hoặc chèn lượt quét của vé đã từng thấy QR. | Hàng đợi lưu trong kho SQLCipher; mỗi sự kiện có mã GUID. Máy chủ lưu giá trị băm SHA-256 của nội dung sự kiện để bảo đảm lũy đẳng và phát hiện sự kiện bị sửa khi gửi lại, đánh số thứ tự lượt quét theo từng thiết bị, đồng thời xác minh lại chữ ký và mã TOTP. |

**[Heading 3] 2.6.4. Bảo vệ dữ liệu cá nhân của hành khách**

Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 có hiệu lực từ ngày 01/01/2026 [19]. Theo Điều 4 Nghị định 356/2025/NĐ-CP, hình ảnh thẻ căn cước, căn cước công dân và thông tin tình trạng sức khỏe thuộc dữ liệu cá nhân nhạy cảm; tổ chức xử lý phải thiết lập quy định phân quyền giới hạn truy cập, quy trình xử lý và biện pháp bảo mật [20]. Bảng 2.42 trình bày phân loại và cách bảo vệ từng nhóm dữ liệu.

*Bảng 2.42: Phân loại và cách bảo vệ dữ liệu cá nhân trong SmartBus*

| Dữ liệu | Phân loại | Cách bảo vệ |
| --- | --- | --- |
| Ảnh CCCD, tệp minh chứng ưu tiên | Nhạy cảm | Chỉ chủ tài khoản và quản trị viên tải được qua API có kiểm tra quyền; tệp lưu trên Cloudinary ở chế độ authenticated (không có đường dẫn công khai) hoặc thư mục máy chủ; nhân viên soát vé không truy cập được. |
| Số CCCD | Cơ bản, dùng để định danh | Mã hóa AES-256-GCM khi lưu trong CSDL, kèm giá trị băm HMAC-SHA256 để tra cứu khớp chính xác mà không cần giải mã. Trên ứng dụng nhân viên và Web quản trị chỉ hiển thị dạng che (giữ 3 số đầu và 4 số cuối); chỉ chủ tài khoản xem được đầy đủ. |
| Số điện thoại, địa chỉ | Cơ bản | Chỉ chủ tài khoản và quản trị viên truy cập. Số điện thoại hiển thị dạng che (giữ 3 số đầu và 2 số cuối) trên ứng dụng nhân viên và Web quản trị. |
| Hồ sơ đối tượng ưu tiên | Có thể chứa thông tin sức khỏe (người khuyết tật) nên xếp vào nhạy cảm | Chỉ chủ tài khoản và quản trị viên duyệt hồ sơ truy cập. |
| Lịch sử lượt đi | Dữ liệu về hành vi đi lại | Chủ tài khoản chỉ xem lịch sử của mình; quản trị viên xem báo cáo tổng hợp. |

Kiểm soát chức năng tra cứu khẩn cấp. Chức năng này chỉ dành cho nhân viên soát vé và quản trị viên, chỉ dùng được khi có phiên soát vé đang mở thuộc chính nhân viên đó và đúng thiết bị của phiên. Hệ thống chỉ tìm theo số CCCD hoặc số điện thoại khớp chính xác, không cho tìm theo tên hay tìm gần đúng. Kết quả chỉ gồm họ tên, số CCCD và số điện thoại đã che, cùng các vé áp dụng cho tuyến của phiên; mọi xác nhận thủ công đều được ghi vào nhật ký soát vé.

**[Heading 3] 2.6.5. Nguồn và chất lượng dữ liệu vận hành**

Dữ liệu trong hệ thống gồm cả dữ liệu có nguồn gốc thực tế và dữ liệu khởi tạo phục vụ thử nghiệm. Bảng 2.43 nêu nguồn, thời điểm và mức độ tin cậy của từng nhóm dữ liệu.

*Bảng 2.43: Nguồn và mức độ tin cậy của dữ liệu vận hành*

| Nhóm dữ liệu | Nguồn và thời điểm | Loại dữ liệu | Ghi chú |
| --- | --- | --- | --- |
| Danh mục 134 tuyến miễn phí (109 tuyến Phụ lục 01, 25 tuyến Phụ lục 02) | Nghị quyết 09/2026/NQ-HĐND ngày 19/06/2026, hiệu lực 01/07–31/12/2026 [1] | Thực tế (mã tuyến, tên tuyến) | Nạp bằng script 04_seed_134_tuyen_NQ09_2026.sql. |
| 24 tuyến tính phí: mã, tên, cự ly, giờ hoạt động, giãn cách, giá vé | Tổng hợp từ bài viết của trang vietnammoi.vn (05/2025), lưu trong tệp xe_buyt_tphcm_2025.xlsx | Thực tế, nguồn thứ cấp | Chưa đối chiếu với nguồn chính thức của cơ quan quản lý vận tải công cộng TP.HCM. Giá vé lấy mức cao nhất của tuyến do chưa tính giá theo chặng. |
| Địa giới hành chính 2 cấp (34 tỉnh/thành, 168 phường/xã của TP.HCM) | provinces.open-api.vn API v2, theo sắp xếp đơn vị hành chính từ 01/07/2025 | Thực tế | Nạp bằng script 06. |
| Trạm dừng và lộ trình chi tiết | Nhập thủ công cho tuyến 01 và tuyến 150 | Minh họa | 156/158 tuyến chưa có danh sách trạm; hệ thống không tự sinh tọa độ giả. |
| Nhóm đối tượng ưu tiên và mức giá ưu đãi | Khởi tạo theo các nhóm của Nghị quyết 29/2024/NQ-HĐND [7] | Khởi tạo, cần đối chiếu | Mức giá cụ thể cần được cập nhật theo văn bản hiện hành trước khi vận hành. |
| Xe buýt, biển số, mã QR dán xe, chuyến xe, lộ trình chiều về | Sinh bằng script 05 và 09 | Dữ liệu demo | Biển số giả lập; mỗi chiều có một chuyến mỗi ngày, có thể tạo thêm trên Web quản trị. |
| Tài khoản, vé, đơn hàng, thanh toán, lượt đi | Phát sinh trong quá trình thử nghiệm | Dữ liệu demo | Thanh toán ở mức mô phỏng. |

Như vậy, danh mục tuyến miễn phí có căn cứ pháp lý rõ ràng, còn biểu giá tuyến tính phí, trạm dừng và lộ trình chi tiết cần được cập nhật từ nguồn chính thức của cơ quan quản lý trước khi đưa vào vận hành thực tế.

## Thay đổi 6 – CHỈ ĐỔI ĐỊNH DẠNG chú thích "Bảng 3.1" (mục 3.3)
Trang bắt đầu: **70**

Không đổi chữ. Đổi kiểu định dạng từ Normal sang DanhMucBang (căn giữa, in nghiêng, giống các chú thích bảng khác) để bảng xuất hiện trong DANH MỤC BẢNG.

## Thay đổi 7 – CHỈ ĐỔI ĐỊNH DẠNG chú thích "Bảng 3.2" (mục 3.3)
Trang bắt đầu: **70**

Không đổi chữ. Đổi kiểu định dạng từ Normal sang DanhMucBang (căn giữa, in nghiêng, giống các chú thích bảng khác) để bảng xuất hiện trong DANH MỤC BẢNG.

## Thay đổi 8 – SỬA (mục: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN)
Trang bắt đầu: **72**
Vị trí: ngay sau đoạn bắt đầu bằng “Trong giai đoạn phát triển tiếp theo, hệ thống có thể mở rộng theo các hướng: Tí…”

**TRƯỚC:**

Ngoài ra, phiên bản hiện tại còn một số giới hạn: xác thực qua VNeID, thẻ ngân hàng, ví điện tử và thanh toán đang ở mức mô phỏng; giá vé 24 tuyến tính phí lấy mức cao nhất toàn tuyến do chưa hỗ trợ tính giá theo chặng; lộ trình chi tiết chưa được nhập thành trạm dừng; chưa có báo cáo lượt đi theo Điều 3, Điều 4 và tuyến tính phí phục vụ quyết toán; chưa có chức năng làm mới gói soát vé giữa phiên. Đây là các hướng ưu tiên hoàn thiện tiếp theo.

**SAU:**

Ngoài ra, phiên bản hiện tại còn một số giới hạn: xác thực qua VNeID, thẻ ngân hàng, ví điện tử và thanh toán đang ở mức mô phỏng; giá vé 24 tuyến tính phí lấy mức cao nhất toàn tuyến do chưa hỗ trợ tính giá theo chặng; lộ trình chi tiết chưa được nhập thành trạm dừng; chưa có báo cáo lượt đi theo Điều 3, Điều 4 và tuyến tính phí phục vụ quyết toán. Đây là các hướng ưu tiên hoàn thiện tiếp theo. Cách hệ thống xử lý gói soát vé giữa phiên, xác thực định danh, quản lý khóa và bảo vệ dữ liệu cá nhân được trình bày tại mục 2.6.

## Thay đổi 9 – THÊM MỚI (mục: TÀI LIỆU THAM KHẢO)
Trang bắt đầu: **74**
Vị trí: ngay sau đoạn bắt đầu bằng “[12]	Trần Đình Quế, Giáo trình phân tích và thiết kế hệ thống thông tin. Học việ…”

**Nội dung thêm:**

[13]	Cổng Thông tin điện tử Chính phủ, “Hà Nội chính thức vận hành hệ thống vé điện tử liên thông giao thông công cộng,” 25/06/2026. [Trực tuyến]. Địa chỉ: https://thanglong.chinhphu.vn/ha-noi-chinh-thuc-van-hanh-he-thong-ve-dien-tu-lien-thong-giao-thong-cong-cong-103260625094945069.htm

[14]	Masabi, “How to progress from visual bus mobile tickets to barcode – Mobile Ticketing 2.0,” 02/02/2017. [Trực tuyến]. Địa chỉ: https://www.masabi.com/news/how-to-progress-from-visual-bus-mobile-tickets-to-barcode-mobile-ticketing-2-0/

[15]	Masabi, “Why mobile tickets must work offline,” 28/10/2019. [Trực tuyến]. Địa chỉ: https://www.masabi.com/news/why-mobile-tickets-must-work-offline/

[16]	European Union Agency for Railways, “Recommendation on TAP TSI revision – Technical document B12,” Oct. 2022. [Trực tuyến]. Địa chỉ: https://www.era.europa.eu/system/files/2022-10/Recommendation%20on%20TAP%20TSI%20Revision%20-%20Technical%20Document%20-%20B12.pdf

[17]	D. M’Raihi, M. Bellare, F. Hoornaert, D. Naccache, and O. Ranen, “HOTP: An HMAC-based one-time password algorithm,” RFC 4226, Dec. 2005. [Trực tuyến]. Địa chỉ: https://www.rfc-editor.org/rfc/rfc4226.html

[18]	E. Barker, Recommendation for Key Management: Part 1 – General, NIST SP 800-57 Part 1 Rev. 5, May 2020. [Trực tuyến]. Địa chỉ: https://doi.org/10.6028/NIST.SP.800-57pt1r5

[19]	Quốc hội, Luật Bảo vệ dữ liệu cá nhân, Luật số 91/2025/QH15, 26/06/2025. [Trực tuyến]. Địa chỉ: https://congbao.chinhphu.vn/van-ban/luat-so-91-2025-qh15-45578.htm

[20]	Chính phủ, “Quy định chi tiết một số điều và biện pháp thi hành Luật Bảo vệ dữ liệu cá nhân,” Nghị định số 356/2025/NĐ-CP, 31/12/2025. [Trực tuyến]. Địa chỉ: https://congbao.cdnchinhphu.vn/180507251028987904/2026/1/17/356signed-1768638052103952849513.pdf

[21]	Expo, “SecureStore,” Expo SDK 58 Documentation. [Trực tuyến]. Địa chỉ: https://docs.expo.dev/versions/v58.0.0/sdk/securestore/
