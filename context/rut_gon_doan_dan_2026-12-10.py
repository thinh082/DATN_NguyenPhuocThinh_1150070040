import docx,sys
d=docx.Document(sys.argv[1])
NEW={
'Thuật toán phát hành và sinh mã QR động':'Sơ đồ 2.21 mô tả cách máy chủ phát hành vé có chữ ký số và cách ví vé tạo mã QR mới sau mỗi 30 giây.',
'Thuật toán soát vé ngoại tuyến kiểm tra':'Sơ đồ 2.22 mô tả các bước máy soát vé kiểm tra một mã QR khi không có mạng: định dạng mã, thông tin vé, chữ ký, mã thời gian và lượt đã quét.',
'Thuật toán đồng bộ ngoại tuyến áp dụng':'Sơ đồ 2.23 mô tả cách máy chủ nhận lại các lượt quét ngoại tuyến, kiểm tra lại từng lượt và tạo cảnh báo khi một vé bị quét trên nhiều máy.',
'Thuật toán nhận diện mã QR cố định':'Sơ đồ 2.24 mô tả việc hành khách quét mã QR dán trên xe để xác định đúng tuyến, chuyến và mua vé nhanh.',
'Thuật toán tính giá vé lượt theo vùng.':'Sơ đồ 2.26 mô tả cách tính giá vé lượt theo vùng. Mỗi chiều của tuyến tính phí được chia đều thành các vùng theo số mức giá; giá vé phụ thuộc số vùng hành khách đi qua từ điểm lên đến điểm xuống. Ví dụ tuyến 62-8 có ba mức 8.000, 12.000 và 18.000 đồng: đi trong một vùng trả 8.000 đồng, qua hai vùng trả 12.000 đồng, đi suốt tuyến trả 18.000 đồng. Mức miễn giảm cho đối tượng ưu tiên tính theo tỷ lệ của giá toàn tuyến, và máy chủ luôn tự tính lại giá khi tạo đơn hàng.',
'Sơ đồ thực thể kết hợp gồm bốn nhóm':'Sơ đồ thực thể kết hợp gồm đủ 34 bảng, chia thành bốn nhóm: người dùng và định danh (Sơ đồ 2.27), đơn hàng, thanh toán và vé (Sơ đồ 2.28), mạng lưới tuyến và giá vùng (Sơ đồ 2.29), soát vé và đồng bộ (Sơ đồ 2.30). Bảng vẽ nét đứt thuộc nhóm khác, chỉ vẽ lại để thể hiện quan hệ. Cấu trúc chi tiết từng bảng được trình bày ở mục 2.4.3.',
'Sơ đồ lớp được chia theo bốn nhóm':'Sơ đồ lớp chia theo bốn nhóm như trên (Sơ đồ 2.31 – Sơ đồ 2.34); mỗi lớp gồm các thuộc tính chính và các thao tác nghiệp vụ liên quan.',
'Mã nguồn gồm ba thành phần':'Hệ thống gồm ba thành phần: máy chủ trung tâm, ứng dụng di động và trang web quản trị. Máy chủ xử lý đăng nhập và phân quyền, hồ sơ ưu tiên, tra cứu 158 tuyến, mua vé và thanh toán, ký số vé, chuẩn bị dữ liệu soát vé ngoại tuyến, tra cứu khẩn cấp và đồng bộ lượt quét.',
'Ứng dụng di động dùng chung':'Ứng dụng di động dùng chung cho hành khách và nhân viên soát vé. Hành khách quét mã QR trên xe để mua vé nhanh và mở ví vé với mã QR đổi sau mỗi 30 giây (Hình 3.1 – Hình 3.10). Nhân viên tải dữ liệu soát vé về máy, quét vé kể cả khi mất mạng và đồng bộ khi có mạng trở lại (Hình 3.16, Hình 3.32 – Hình 3.35). Trang web quản trị dùng để quản lý danh mục vận hành, duyệt hồ sơ, xử lý cảnh báo và xuất báo cáo (Hình 3.17 – Hình 3.21).',
'Với chức năng giá vé theo vùng và hủy vé':'Hành khách chọn điểm lên, điểm xuống để xem giá theo vùng trước khi mua, và có thể hủy vé chưa dùng trong 15 phút để yêu cầu hoàn tiền; quản trị viên cấu hình tỷ lệ hoàn và xử lý yêu cầu hoàn tiền (Hình 3.6, Hình 3.11, Hình 3.22 – Hình 3.24).',
'Với chức năng thanh toán trực tuyến':'Hành khách có thể thanh toán qua cổng VNPAY (môi trường thử nghiệm). Sau khi hành khách trả tiền trên trang VNPAY, máy chủ nhận kết quả từ VNPAY, kiểm tra hợp lệ rồi mới phát hành vé; ứng dụng tự cập nhật trạng thái và mở ví vé (TC-11, Bảng 3.2; Hình 3.13 – Hình 3.15, Hình 3.31).',
'Ở phân hệ quản trị vận hành':'Quản trị viên còn quản lý lộ trình hai chiều theo từng phiên bản, khởi tạo chuyến cho ngày mới, quản lý thiết bị soát vé, khóa tài khoản và tạm khóa hoặc mở khóa vé kèm lý do (Hình 3.25 – Hình 3.30).',
}
done=set()
for p in d.paragraphs:
    if p.style.name!='Normal': continue
    for k,v in NEW.items():
        if p.text.startswith(k) and k not in done:
            p.runs[0].text=v
            for r in p.runs[1:]: r._r.getparent().remove(r._r)
            done.add(k)
assert len(done)==len(NEW), set(NEW)-done
# kiem tra so hinh/so do tham chieu
import re
caps={}
for p in d.paragraphs:
    m=re.match(r'(Sơ đồ 2\.\d+|Hình 3\.\d+)\. (.*)',p.text)
    if m and p.style.name in ('DanhMucSoDo','DanhMucHinh'): caps[m.group(1)]=m.group(2)[:60]
for k in ['Sơ đồ 2.21','Sơ đồ 2.22','Sơ đồ 2.23','Sơ đồ 2.24','Sơ đồ 2.26','Sơ đồ 2.27','Sơ đồ 2.30','Sơ đồ 2.31','Sơ đồ 2.34','Hình 3.1','Hình 3.6','Hình 3.10','Hình 3.11','Hình 3.13','Hình 3.15','Hình 3.16','Hình 3.17','Hình 3.21','Hình 3.22','Hình 3.24','Hình 3.25','Hình 3.30','Hình 3.31','Hình 3.32','Hình 3.35']:
    print(k,'=',caps.get(k))
d.save(sys.argv[2]); print('rut gon',len(done),'doan')
