import copy, os, re, sys
import docx
from docx.shared import Cm
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph
from PIL import Image

SRC, DST = sys.argv[1], sys.argv[2]
DG = r'E:\Project\DATN_NguyenPhuocThinh_1150070040\word\diagrams'
d = docx.Document(SRC)
body = d.element.body
LABELS = ['Mã use case', 'Tên use case', 'Mô tả', 'Tác nhân', 'Mức độ ưu tiên', 'Điểm kích hoạt', 'Điều kiện tiên quyết',
          'Điều kiện sau cùng', 'Luồng chính', 'Luồng thay thế', 'Luồng ngoại lệ', 'Quy tắc nghiệp vụ', 'Yêu cầu nghiệp vụ']


def B(*x):
    return ['•  ' + i for i in x]


UC = [
    ('UC01', 'Đăng nhập và phân quyền', 'Người dùng xác thực tài khoản để sử dụng các chức năng theo đúng vai trò của mình.',
     'Hành khách, Nhân viên soát vé, Quản trị viên', 'Cao', 'Người dùng mở ứng dụng hoặc trang quản trị và chọn Đăng nhập.',
     B('Người dùng đã có tài khoản.', 'Thiết bị có kết nối mạng.'),
     B('Phiên đăng nhập được tạo và lưu an toàn trên thiết bị.', 'Người dùng vào đúng màn hình chính theo vai trò.'),
     ['1 Người dùng nhập email hoặc số điện thoại và mật khẩu.', '2 Hệ thống kiểm tra thông tin và trạng thái tài khoản.',
      '3 Hệ thống tạo phiên đăng nhập theo vai trò.', '4 Hệ thống chuyển người dùng vào màn hình chính tương ứng.'],
     ['AF1 – Hành khách chưa có tài khoản', '1a. Hành khách đăng ký tài khoản mới rồi quay lại bước 1.'],
     ['EF1 – Sai thông tin đăng nhập', '2a. Hệ thống báo thông tin đăng nhập không chính xác.',
      'EF2 – Tài khoản bị khóa', '2b. Hệ thống từ chối đăng nhập và thông báo tài khoản bị khóa.'],
     ['BR-01: Mật khẩu được băm, không lưu dạng văn bản rõ.', 'BR-02: Mỗi chức năng chỉ mở cho đúng vai trò được phép.'],
     ['NFR-01: Phản hồi đăng nhập dưới 1,5 giây.', 'NFR-02: Phiên hết hạn phải đăng nhập lại.']),
    ('UC02', 'Nộp và duyệt hồ sơ đối tượng ưu tiên', 'Hành khách thuộc nhóm ưu tiên nộp minh chứng để quản trị viên duyệt, sau đó được hưởng giá vé ưu đãi.',
     'Hành khách, Quản trị viên', 'Trung bình', 'Hành khách mở mục Hồ sơ ưu tiên trên ứng dụng.',
     B('Hành khách đã đăng nhập.', 'Hành khách có ảnh hoặc tệp PDF minh chứng.'),
     B('Hồ sơ được lưu ở trạng thái chờ duyệt.', 'Khi được duyệt, giá ưu đãi tự áp dụng khi mua vé.'),
     ['1 Hành khách chọn nhóm đối tượng và tải tệp minh chứng.', '2 Hệ thống kiểm tra tệp, lưu và tạo hồ sơ chờ duyệt.',
      '3 Quản trị viên xem hồ sơ và minh chứng trên trang quản trị.', '4 Quản trị viên duyệt hồ sơ.',
      '5 Hệ thống kích hoạt mức giá ưu đãi cho hành khách.'],
     ['AF1 – Cập nhật minh chứng khi đang chờ duyệt', '1a. Hành khách tải tệp mới thay tệp cũ; hồ sơ vẫn chờ duyệt.'],
     ['EF1 – Tệp sai định dạng hoặc quá dung lượng', '2a. Hệ thống từ chối và yêu cầu chọn lại tệp.',
      'EF2 – Quản trị viên từ chối hồ sơ', '4a. Quản trị viên nhập lý do; hành khách nhận thông báo.'],
     ['BR-01: Chỉ chủ hồ sơ và quản trị viên được xem minh chứng.', 'BR-02: Giá ưu đãi chỉ áp dụng khi hồ sơ đã được duyệt.'],
     ['NFR-01: Tải tệp minh chứng dưới 3 giây trên mạng di động thông thường.']),
    ('UC03', 'Mua vé và phát hành vé QR động', 'Hành khách chọn tuyến tính phí, thanh toán và nhận vé điện tử có chữ ký số, hiển thị bằng mã QR đổi sau mỗi 30 giây.',
     'Hành khách', 'Cao', 'Hành khách chọn Mua vé hoặc quét mã QR dán trên xe.',
     B('Hành khách đã đăng nhập.', 'Tuyến và biểu giá đang hoạt động; thiết bị có mạng.'),
     B('Đơn hàng và giao dịch thanh toán được ghi nhận.', 'Vé có chữ ký số xuất hiện trong ví hành khách.'),
     ['1 Hành khách chọn tuyến tính phí hoặc quét mã QR trên xe.',
      '2 Nếu tuyến tính giá theo vùng, hành khách chọn chiều, điểm lên, điểm xuống và xem giá tạm tính.',
      '3 Hành khách bấm Mua vé; máy chủ tính lại giá, áp dụng ưu đãi và tạo đơn hàng.',
      '4 Hành khách thanh toán qua VNPAY (Bảng 2.4) hoặc thanh toán mô phỏng.', '5 Hệ thống ký số và phát hành vé vào ví.'],
     ['AF1 – Vé 0 đồng (miễn phí hoặc ưu đãi 100%)', '3a. Bỏ qua bước thanh toán, phát hành vé ngay.',
      'AF2 – Tuyến chỉ có một mức giá', '2a. Bỏ qua bước chọn chặng.'],
     ['EF1 – Thanh toán thất bại hoặc bị hủy', '4a. Hệ thống không phát hành vé.',
      'EF2 – Bấm mua nhiều lần do mạng chậm', '3b. Hệ thống trả lại đơn cũ, không tạo trùng đơn hay vé.'],
     ['BR-01: Mỗi vé có chữ ký số và bí mật mã QR riêng.', 'BR-02: Giá vé luôn do máy chủ tính lại khi tạo đơn.'],
     ['NFR-01: Tạo đơn và phát hành vé dưới 2 giây.', 'NFR-02: Mã QR đổi đúng chu kỳ 30 giây.']),
    ('UC04', 'Thanh toán đơn hàng qua cổng VNPAY', 'Hành khách thanh toán đơn vé qua cổng VNPAY (môi trường thử nghiệm); máy chủ nhận kết quả từ VNPAY để xác nhận đơn và phát hành vé.',
     'Hành khách (chính), Cổng thanh toán VNPAY (phụ)', 'Cao', 'Hành khách bấm Thanh toán qua VNPAY trên màn hình thanh toán.',
     B('Đơn hàng của chính hành khách đang chờ thanh toán, còn hạn và có số tiền lớn hơn 0.'),
     B('Giao dịch được ghi nhận thành công hoặc thất bại.', 'Khi thành công, đơn được xác nhận và vé được phát hành.'),
     ['1 Hành khách bấm Thanh toán qua VNPAY.',
      '2 Máy chủ kiểm tra đơn, tạo giao dịch và trả liên kết thanh toán có chữ ký, hiệu lực tối đa 15 phút.',
      '3 Hành khách thanh toán trên trang VNPAY.', '4 VNPAY gửi kết quả về máy chủ; máy chủ kiểm tra chữ ký và số tiền.',
      '5 Thanh toán thành công: máy chủ xác nhận đơn và phát hành vé.', '6 Ứng dụng tự cập nhật trạng thái và mở ví vé.'],
     ['AF1 – Hành khách hủy hoặc thanh toán không thành công',
      '4a. Giao dịch ghi thất bại, đơn vẫn chờ thanh toán; hành khách có thể thanh toán lại khi đơn còn hạn.'],
     ['EF1 – Đơn không hợp lệ', '2a. Hệ thống từ chối tạo liên kết và báo lỗi.',
      'EF2 – Kết quả không hợp lệ hoặc gửi lặp', '4b. Máy chủ bỏ qua, không cập nhật đơn.'],
     ['BR-01: Chỉ kết quả có chữ ký hợp lệ mới được cập nhật đơn hàng.', 'BR-02: Mỗi đơn chỉ phát hành vé một lần.'],
     ['NFR-01: Ứng dụng cập nhật trạng thái trong khoảng 3 giây sau khi máy chủ nhận kết quả.']),
    ('UC05', 'Soát vé ngoại tuyến bằng mã QR động', 'Nhân viên quét mã QR của hành khách để xác thực vé ngay trên máy, kể cả khi mất mạng.',
     'Nhân viên soát vé', 'Cao', 'Nhân viên mở phiên soát vé trên chuyến và quét mã QR.',
     B('Nhân viên đã chọn thiết bị, tuyến và chuyến đang chạy.', 'Gói dữ liệu soát vé đã được tải về máy; ứng dụng có quyền dùng camera.'),
     B('Kết quả chấp nhận hoặc từ chối được lưu trên máy để đồng bộ.', 'Màn hình báo màu và phát âm thanh tương ứng.'),
     ['1 Nhân viên quét mã QR trên điện thoại hành khách.', '2 Ứng dụng tìm vé trong gói dữ liệu trên máy.',
      '3 Ứng dụng kiểm tra hạn vé, đúng tuyến và chữ ký số.', '4 Ứng dụng kiểm tra mã thời gian và lượt đã quét.',
      '5 Vé hợp lệ: báo xanh, phát âm báo và lưu lượt quét.'],
     ['AF1 – Thiết bị đang có mạng', '5a. Lượt quét được gửi lên máy chủ ngay sau khi quét.'],
     ['EF1 – Mã giả hoặc chữ ký không hợp lệ', '3a. Báo đỏ và lưu lý do từ chối.',
      'EF2 – Mã đã hết hạn hoặc vé đã dùng', '4a. Từ chối và hiển thị rõ lý do.'],
     ['BR-01: Dữ liệu soát vé lưu trên máy được mã hóa.', 'BR-02: Vé lượt chỉ được chấp nhận một lần.'],
     ['NFR-01: Mỗi lượt kiểm tra dưới 0,5 giây.', 'NFR-02: Hoạt động bình thường khi không có mạng.']),
    ('UC06', 'Đồng bộ lượt quét và phát hiện quét trùng', 'Khi có mạng, ứng dụng gửi các lượt quét ngoại tuyến lên máy chủ để kiểm tra lại, công nhận lượt đi và phát hiện vé bị quét trên nhiều máy.',
     'Nhân viên soát vé', 'Cao', 'Thiết bị có mạng trở lại hoặc nhân viên bấm Đồng bộ.',
     B('Trên máy còn lượt quét chưa đồng bộ.', 'Thiết bị kết nối được với máy chủ.'),
     B('Lượt hợp lệ được công nhận là lượt đi.', 'Lượt quét trùng bị từ chối và tạo cảnh báo gian lận.'),
     ['1 Ứng dụng gửi các lượt quét chưa đồng bộ lên máy chủ.', '2 Máy chủ bỏ qua các lượt đã xử lý trước đó.',
      '3 Máy chủ kiểm tra lại chữ ký, mã thời gian và trạng thái vé.', '4 Lượt hợp lệ được ghi nhận thành lượt đi.',
      '5 Máy chủ trả kết quả; ứng dụng đánh dấu các lượt đã đồng bộ.'],
     ['AF1 – Gửi lại lượt đã xử lý', '2a. Máy chủ trả lại kết quả cũ, không ghi trùng.'],
     ['EF1 – Một vé bị quét trên hai máy', '3a. Từ chối lượt sau và tạo cảnh báo gian lận.',
      'EF2 – Mất mạng giữa chừng', '1a. Giữ trạng thái chưa đồng bộ để gửi lại.'],
     ['BR-01: Gửi lại nhiều lần không sinh trùng lượt đi.', 'BR-02: Mọi lượt bị từ chối đều được lưu lại để đối soát.'],
     ['NFR-01: Đồng bộ 50 lượt quét dưới 3 giây.']),
    ('UC07', 'Quản trị tuyến, chuyến và xử lý cảnh báo', 'Quản trị viên quản lý danh mục vận hành trên trang quản trị, xem thống kê và xử lý các cảnh báo gian lận.',
     'Quản trị viên', 'Trung bình', 'Quản trị viên đăng nhập trang quản trị và chọn chức năng.',
     B('Tài khoản có vai trò quản trị viên.'),
     B('Danh mục vận hành được cập nhật.', 'Cảnh báo được xử lý và thống kê được làm mới.'),
     ['1 Quản trị viên mở bảng điều khiển.', '2 Quản trị viên thêm hoặc sửa tuyến, lộ trình, xe, chuyến, thiết bị hoặc biểu giá.',
      '3 Hệ thống kiểm tra và lưu thay đổi.', '4 Quản trị viên mở cảnh báo gian lận và xem lịch sử quét.',
      '5 Quản trị viên khóa vé vi phạm hoặc giữ hiệu lực, rồi đóng cảnh báo.'],
     ['AF1 – Bắt đầu ngày mới', '2a. Quản trị viên khởi tạo chuyến cho ngày mới; các chuyến cũ được kết thúc.',
      'AF2 – Xuất báo cáo', '1a. Quản trị viên lọc theo thời gian và xuất tệp báo cáo.'],
     ['EF1 – Dữ liệu thiếu hoặc trùng mã', '3a. Hệ thống báo lỗi và yêu cầu sửa lại.'],
     ['BR-01: Mọi thay đổi trạng thái vé đều ghi lại người xử lý và thời điểm.', 'BR-02: Chỉ lượt đi hợp lệ được tính vào số liệu đối soát.'],
     ['NFR-01: Tải danh sách 134 tuyến và thống kê dưới 2 giây.']),
    ('UC08', 'Thẻ đi xe miễn phí: xác thực định danh và sử dụng thẻ', 'Hành khách xác thực định danh để nhận thẻ đi xe miễn phí trên 134 tuyến theo Nghị quyết 09/2026/NQ-HĐND; nhân viên soát thẻ trên chuyến xe.',
     'Hành khách, Nhân viên soát vé', 'Cao', 'Hành khách mở Thông tin hành chính hoặc mục "134 tuyến xe buýt miễn phí" trong ví vé.',
     B('Hành khách đã đăng nhập.', 'Nhân viên đã mở phiên soát vé trên chuyến.'),
     B('Mỗi tài khoản có tối đa một thẻ còn hiệu lực.', 'Mỗi thẻ có tối đa một lượt đi hợp lệ trên mỗi chuyến.'),
     ['1 Hành khách nhập số CCCD, địa chỉ và lưu.',
      '2 Hành khách xác thực bằng ảnh mặt trước CCCD (VNeID, thẻ ngân hàng, ví điện tử ở mức mô phỏng).',
      '3 Hệ thống cấp thẻ miễn phí có chữ ký số, hạn đến 31/12/2026.', '4 Hành khách mở thẻ; ứng dụng hiển thị mã QR đổi sau mỗi 30 giây.',
      '5 Nhân viên quét mã; máy soát kiểm tra thẻ, phạm vi tuyến và lượt trong chuyến rồi ghi nhận lượt đi.'],
     ['AF1 – Hành khách mất mạng', '4a. Ứng dụng dùng thẻ đã lưu trên máy.',
      'AF2 – Hành khách đổi số CCCD', '1a. Trạng thái xác thực bị hủy, phải xác thực lại.'],
     ['EF1 – Chuyến thuộc tuyến tính phí', '5a. Từ chối vì thẻ không áp dụng cho tuyến này.',
      'EF2 – Thẻ đã có lượt trên chuyến', '5b. Từ chối vì thẻ đã được sử dụng.'],
     ['BR-01: Thẻ chỉ áp dụng cho 134 tuyến theo Nghị quyết 09/2026/NQ-HĐND.', 'BR-02: Ảnh CCCD chỉ chủ tài khoản và quản trị viên được xem.'],
     ['NFR-01: Kiểm tra thẻ dưới 0,5 giây, kể cả khi mất mạng.']),
    ('UC09', 'Quản lý nhóm đối tượng ưu tiên và chính sách giá vé tuyến', 'Quản trị viên quản lý nhóm đối tượng ưu tiên, chính sách giá của tuyến và tỷ lệ hoàn tiền mà không cần sửa mã nguồn.',
     'Quản trị viên', 'Trung bình', 'Quản trị viên mở trang Nhóm đối tượng, Tuyến xe hoặc Biểu giá.',
     B('Quản trị viên đã đăng nhập trang quản trị.'),
     B('Nhóm đối tượng, chính sách tuyến và tỷ lệ hoàn được cập nhật và áp dụng ngay.'),
     ['1 Quản trị viên thêm hoặc sửa nhóm đối tượng ưu tiên.',
      '2 Quản trị viên chọn chính sách giá cho tuyến (tính phí hoặc miễn phí theo Nghị quyết).',
      '3 Quản trị viên cấu hình tỷ lệ hoàn khi hủy cho từng biểu giá.',
      '4 Hệ thống lưu và áp dụng cho tra cứu, mua vé, hủy vé và soát vé.'],
     ['AF1 – Chính sách miễn phí hết hiệu lực (sau 31/12/2026)', '2a. Tuyến tự chuyển sang tính phí.'],
     ['EF1 – Mã nhóm trùng hoặc sai định dạng', '1a. Hệ thống báo lỗi.',
      'EF2 – Sửa nhóm Phổ thông', '1b. Không cho đổi mã hoặc khóa nhóm mặc định.'],
     ['BR-01: Nhóm ưu tiên mới cần có biểu giá tương ứng mới bán được vé.', 'BR-02: Để trống tỷ lệ hoàn nghĩa là không cho hủy vé.'],
     ['NFR-01: Thay đổi có hiệu lực ngay, không cần khởi động lại hệ thống.']),
    ('UC10', 'Hủy vé và hoàn tiền', 'Hành khách hủy vé chưa sử dụng trong 15 phút kể từ khi phát hành để yêu cầu hoàn tiền; quản trị viên chuyển khoản và chốt kết quả.',
     'Hành khách, Quản trị viên', 'Trung bình', 'Hành khách bấm Hủy vé trong ví vé.',
     B('Vé của hành khách chưa sử dụng, còn hạn và trong 15 phút kể từ khi phát hành.', 'Biểu giá cho phép hủy và vé có thu tiền.'),
     B('Vé bị thu hồi khỏi ví.', 'Yêu cầu hoàn tiền được chốt là đã hoàn hoặc bị từ chối.'),
     ['1 Hành khách bấm Hủy vé; ứng dụng hiển thị số tiền được hoàn và thời gian còn lại.',
      '2 Hành khách nhập tài khoản ngân hàng nhận tiền và xác nhận hai lần.',
      '3 Hệ thống thu hồi vé và tạo yêu cầu hoàn tiền chờ xử lý.',
      '4 Quản trị viên xem chi tiết yêu cầu và chuyển khoản thủ công.',
      '5 Quản trị viên xác nhận đã hoàn tiền kèm mã giao dịch; hành khách thấy kết quả trên ứng dụng.'],
     ['AF1 – Quản trị viên từ chối yêu cầu', '5a. Quản trị viên nhập lý do; vé vẫn ở trạng thái đã hủy.'],
     ['EF1 – Vé không đủ điều kiện hủy (quá 15 phút, đã dùng hoặc vé 0 đồng)', '1a. Hệ thống báo lý do và không cho hủy.',
      'EF2 – Thao tác lặp', '3a. Vé đã có yêu cầu hoặc yêu cầu đã xử lý thì hệ thống từ chối.'],
     ['BR-01: Số tiền hoàn bằng tỷ lệ hoàn nhân số tiền thực trả, không vượt số đã trả.',
      'BR-02: Số tài khoản được mã hóa; danh sách chỉ hiện 4 số cuối.'],
     ['NFR-01: Số tài khoản đầy đủ chỉ hiện cho quản trị viên khi yêu cầu đang chờ xử lý.']),
]

TITLES = {  # tieu de bang moi (theo thu tu)
    'UC01': 'Đặc tả use case đăng nhập và phân quyền',
    'UC02': 'Đặc tả use case nộp và duyệt hồ sơ ưu tiên',
    'UC03': 'Đặc tả use case mua vé và phát hành vé QR động',
    'UC04': 'Đặc tả use case thanh toán đơn hàng qua cổng VNPAY',
    'UC05': 'Đặc tả use case soát vé ngoại tuyến bằng mã QR động',
    'UC06': 'Đặc tả use case đồng bộ ngoại tuyến và phát hiện quét trùng',
    'UC07': 'Đặc tả use case quản trị tuyến, chuyến và xử lý cảnh báo',
    'UC08': 'Đặc tả use case thẻ đi xe miễn phí (xác thực định danh và sử dụng thẻ)',
    'UC09': 'Đặc tả use case quản lý nhóm đối tượng ưu tiên và chính sách giá vé tuyến',
    'UC10': 'Đặc tả use case hủy vé và hoàn tiền',
}


def set_par(p, text):
    runs = p.runs
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)


# bang UC hien co (theo thu tu caption Bang 2.1 .. 2.12)
caps = [p for p in d.paragraphs if p.style.name == 'DanhMucBang' and re.match(r'Bảng 2\.\d+: Đặc tả use case', p.text)]
assert len(caps) == 12, len(caps)
tbls = []
for c in caps:
    t = c._p.getnext()
    while t.tag != qn('w:tbl'):
        t = t.getnext()
    tbls.append(t)
TPL = copy.deepcopy(tbls[0])
tpl = Table(TPL, d._body)
assert [r.cells[0].text.strip() for r in tpl.rows] == LABELS

# giu caption/bang 1-8, 10, 11; xoa 9 va 12 (da gop vao 8 va 11)
keep = [0, 1, 2, 3, 4, 5, 6, 7, 9, 10]
for i in (8, 11):
    nxt = caps[i]._p.getnext()
    while nxt is not tbls[i]:
        n2 = nxt.getnext(); nxt.getparent().remove(nxt); nxt = n2
    tbls[i].getparent().remove(tbls[i])
    caps[i]._p.getparent().remove(caps[i]._p)

for k, i in enumerate(keep):
    uc = UC[k]
    new = copy.deepcopy(TPL)
    tbls[i].addprevious(new)
    tbls[i].getparent().remove(tbls[i])
    nt = Table(new, d._body)
    vals = [[uc[0]], [uc[1]], [uc[2]], [uc[3]], [uc[4]], [uc[5]], uc[6], uc[7], uc[8], uc[9], uc[10], uc[11], uc[12]]
    for r, lines in zip(nt.rows, vals):
        cell = r.cells[1]
        ps = cell.paragraphs
        base = ps[0]._p
        for p in ps[1:]:
            p._p.getparent().remove(p._p)
        prev = base
        for _ in lines[1:]:
            e = copy.deepcopy(base)
            prev.addnext(e)
            prev = e
        for p, t in zip(cell.paragraphs, lines):
            set_par(p, t)
    c = caps[i]
    m = re.match(r'(Bảng 2\.)(\d+)(: )', c.text)
    set_par(c, f'Bảng 2.@{k + 1}: ' + TITLES[uc[0]])

# danh so lai toan bo Bang 2.x (caption + tham chieu): cu -> moi
caps2 = [p for p in d.paragraphs if p.style.name == 'DanhMucBang' and re.match(r'Bảng 2\.(\d+|@\d+): ', p.text)]
mp = {}
for k, p in enumerate(caps2, 1):
    m = re.match(r'Bảng 2\.(@?)(\d+): ', p.text)
    if not m.group(1):
        mp[int(m.group(2))] = k
    set_par(p, f'Bảng 2.{k}: ' + p.text[m.end():])
mp.update({10: 9, 11: 10})
pars = [Paragraph(e, d) for e in body.iter(qn('w:p'))]
for p in pars:
    if p.style.name.lower().startswith('toc') or p.style.name == 'DanhMucBang':
        continue
    for r in p.runs:
        if re.search(r'Bảng 2\.\d+', r.text):
            r.text = re.sub(r'Bảng 2\.(\d+)', lambda m: f'Bảng 2.{mp.get(int(m.group(1)), int(m.group(1)))}' if int(m.group(1)) > 8 else m.group(0), r.text)

for p in [Paragraph(e, d) for e in body.iter(qn('w:p'))]:
    if 'từ Bảng 2.1 đến Bảng 2.12.' in p.text and 'ca sử dụng' in p.text:
        set_par(p, p.text.replace('từ Bảng 2.1 đến Bảng 2.12.', 'từ Bảng 2.1 đến Bảng 2.10.'))

# so do lop: thay anh moi (boi so 1 / 1..*)
M = {'Sơ đồ 2.31. ': 'Hinh_Class_1_NguoiDung_DinhDanh.png', 'Sơ đồ 2.32. ': 'Hinh_Class_2_DonHang_ThanhToan_Ve.png',
     'Sơ đồ 2.33. ': 'Hinh_Class_3_MangLuoi_GiaVung.png', 'Sơ đồ 2.34. ': 'Hinh_Class_4_SoatVe_DongBo.png'}
for p in d.paragraphs:
    for k, f in M.items():
        if p.style.name == 'DanhMucSoDo' and p.text.startswith(k):
            img = p._p.getprevious()
            for r in img.findall(qn('w:r')):
                img.remove(r)
            path = os.path.join(DG, f)
            w, h = Image.open(path).size
            Paragraph(img, d._body).add_run().add_picture(path, width=Cm(min(15.6, 21.5 * w / h)))
d.save(DST)
print('bang UC: 12 -> 10; map so bang cu->moi (tu 9):', {k: v for k, v in mp.items() if k >= 9})
