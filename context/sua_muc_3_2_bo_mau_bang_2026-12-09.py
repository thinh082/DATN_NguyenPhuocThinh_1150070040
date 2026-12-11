import docx,sys
from docx.oxml.ns import qn
d=docx.Document(sys.argv[1])
NEW={
'Toàn bộ mã nguồn được tổ chức thành ba dự án':'Mã nguồn gồm ba thành phần: máy chủ xử lý trung tâm, ứng dụng di động và trang web quản trị, kèm công cụ khởi tạo khóa ký số và bộ kiểm thử tự động. Phía máy chủ đã cài đặt các chức năng: đăng nhập và phân quyền theo vai trò, quản lý hồ sơ ưu tiên kèm tệp minh chứng lưu trên dịch vụ đám mây, tra cứu 158 tuyến, lộ trình và chuyến xe, nhận diện mã QR dán trên xe, tạo đơn hàng không bị trùng khi gửi lặp, thanh toán qua cổng VNPAY (môi trường thử nghiệm) hoặc thanh toán mô phỏng, ký số vé điện tử, tạo gói dữ liệu soát vé ngoại tuyến, tra cứu khẩn cấp theo CCCD hoặc số điện thoại và đồng bộ lượt quét để phát hiện quét trùng.',
'Phía Mobile đã hoàn thiện ứng dụng dùng chung':'Ứng dụng di động dùng chung cho hành khách và nhân viên soát vé, tự chuyển giao diện theo vai trò khi đăng nhập. Hành khách mua vé nhanh bằng cách quét mã QR dán trên xe và mở ví vé với mã QR đổi sau mỗi 30 giây; màn hình ví vé chặn chụp màn hình và tự tăng độ sáng. Nhân viên soát vé chọn thiết bị, tuyến và chuyến, tải gói dữ liệu kiểm tra về máy (được mã hóa), quét vé bằng camera kể cả khi mất mạng, cập nhật gói giữa phiên, tra cứu khẩn cấp để xác nhận lên xe thủ công hoặc tạm khóa vé nghi vấn, và đồng bộ lượt quét khi có mạng trở lại. Trang web quản trị có bảng điều khiển tổng quan, quản lý danh mục vận hành, in mã QR dán xe, duyệt hồ sơ ưu tiên, xử lý cảnh báo gian lận và xuất báo cáo.',
'Ở chức năng giá vé theo vùng và hủy vé':'Với chức năng giá vé theo vùng và hủy vé – hoàn tiền, ứng dụng hành khách có màn hình chi tiết tuyến hiển thị cự ly, giờ hoạt động và các mức giá; hành khách chọn chiều đi, điểm lên và điểm xuống để xem giá tạm tính trước khi mua (khi quét mã QR trên xe, chiều đi được chọn sẵn). Ví vé hiển thị chặng đã mua và nút Hủy vé cho vé còn đủ điều kiện, kèm số tiền được hoàn, thời gian còn lại trong hạn 15 phút, biểu mẫu nhập tài khoản nhận hoàn tiền có xác nhận hai lần và mục theo dõi yêu cầu hoàn tiền. Trên trang quản trị, quản trị viên cấu hình tỷ lệ hoàn khi hủy cho từng biểu giá, xem danh sách và chi tiết yêu cầu hoàn tiền (số tài khoản đầy đủ chỉ hiện khi yêu cầu đang chờ xử lý), rồi xác nhận đã chuyển khoản kèm mã giao dịch hoặc từ chối kèm lý do.',
'Ở chức năng thanh toán, máy chủ bổ sung':'Với chức năng thanh toán trực tuyến, hệ thống kết nối cổng VNPAY ở môi trường thử nghiệm (sandbox). Khi hành khách chọn thanh toán qua VNPAY, máy chủ kiểm tra đơn hàng, tạo giao dịch và trả về liên kết thanh toán có chữ ký điện tử, hiệu lực tối đa 15 phút. Hành khách thanh toán trên trang của VNPAY, sau đó VNPAY gửi thông báo kết quả về máy chủ. Máy chủ kiểm tra chữ ký, số tiền và chỉ xử lý mỗi thông báo một lần: nếu thành công thì xác nhận đơn hàng và phát hành vé, nếu thất bại hoặc hành khách hủy thì giữ đơn ở trạng thái chờ thanh toán. Ứng dụng tự kiểm tra trạng thái đơn sau mỗi 3 giây và mở ví vé khi thanh toán xong. Thông tin kết nối cổng thanh toán được lưu riêng, trong đó khóa bí mật được mã hóa. Chức năng đã được thử với tài khoản thử nghiệm của VNPAY (TC-17, Bảng 3.2; Hình 3.13 – Hình 3.15).',
'Ở phân hệ quản trị vận hành, Web Admin':'Ở phân hệ quản trị vận hành, quản trị viên quản lý lộ trình theo hai chiều đi và về; mỗi lần thay đổi danh sách trạm, hệ thống tạo phiên bản lộ trình mới và tự kết thúc hiệu lực của phiên bản cũ, không cho phép hai phiên bản trùng thời gian hiệu lực. Chức năng “Khởi tạo ngày mới” trên trang Chuyến xe kết thúc các chuyến của ngày cũ cùng các phiên soát vé còn mở và tạo chuyến mới cho từng tuyến, từng chiều. Quản trị viên cũng khai báo và bật/tắt thiết bị soát vé, khóa hoặc mở khóa tài khoản người dùng, tạm khóa vé nghi vấn và mở khóa lại sau khi đối soát; mỗi lần tạm khóa hoặc mở khóa vé đều phải nhập lý do và được lưu vào nhật ký (Hình 3.25 – Hình 3.30).',
}
done=set()
for p in d.paragraphs:
    for k,v in NEW.items():
        if p.text.startswith(k):
            p.runs[0].text=v
            for r in p.runs[1:]: r._r.getparent().remove(r._r)
            done.add(k)
assert len(done)==5, set(NEW)-done
n=0
for t in d.tables:
    if t.rows[0].cells[0].text.strip() in ('Hạng mục','Mã TC'):
        for shd in list(t._tbl.iter(qn('w:shd'))):
            shd.set(qn('w:fill'),'FFFFFF'); shd.set(qn('w:color'),'auto'); shd.set(qn('w:val'),'clear'); n+=1
        for c in list(t._tbl.iter(qn('w:color'))):
            c.set(qn('w:val'),'000000'); n+=1
        for c in t._tbl.iter(qn('w:rPr')):
            for th in c.findall(qn('w:color')):
                for a in [qn('w:themeColor'),qn('w:themeShade'),qn('w:themeTint')]:
                    th.attrib.pop(a,None)
print('sua 5 doan; bo mau',n,'thuoc tinh')
d.save(sys.argv[2])
