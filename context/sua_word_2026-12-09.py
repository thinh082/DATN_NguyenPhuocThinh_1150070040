import copy, re, sys
import docx
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

SRC, DST = sys.argv[1], sys.argv[2]
d = docx.Document(SRC)
body = d.element.body
log = []


def all_pars():
    return [Paragraph(e, d) for e in body.iter(qn('w:p'))]


def is_toc(p):
    return p.style is not None and p.style.name.lower().startswith('toc')


def replace_in_par(p, old, new):
    runs = p.runs
    full = ''.join(r.text for r in runs)
    i = full.find(old)
    if i < 0:
        return False
    j = i + len(old)
    pos = 0
    sr = er = None
    for k, r in enumerate(runs):
        L = len(r.text)
        if sr is None and i < pos + L:
            sr, so = k, i - pos
        if sr is not None and j <= pos + L:
            er, eo = k, j - pos
            break
        pos += L
    if sr == er:
        t = runs[sr].text
        runs[sr].text = t[:so] + new + t[eo:]
    else:
        runs[sr].text = runs[sr].text[:so] + new
        for k in range(sr + 1, er):
            runs[k].text = ''
        runs[er].text = runs[er].text[eo:]
    return True


def rep(old, new, count=1):
    n = 0
    for p in all_pars():
        if is_toc(p):
            continue
        while old in p.text and n < 50:
            if not replace_in_par(p, old, new):
                break
            n += 1
            if old in new:
                break
    assert n == count, f'{n} != {count}: {old[:70]}'
    log.append(f'thay ({n}): {old[:60]} -> {new[:60]}')


def set_par_text(p, text, rpr=None):
    runs = p.runs
    if not runs:
        r = p.add_run('')
        if rpr is not None:
            r._r.insert(0, copy.deepcopy(rpr))
        runs = p.runs
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)


def set_cell(cell, text):
    ps = cell.paragraphs
    rpr = None
    if not ps[0].runs:
        tr = cell._tc.getparent()
        found = tr.findall('.//' + qn('w:rPr'))
        rpr = found[0] if found else None
    set_par_text(ps[0], text, rpr)
    for p in ps[1:]:
        p._p.getparent().remove(p._p)


def strip_bookmarks(el):
    for b in el.findall('.//' + qn('w:bookmarkStart')) + el.findall('.//' + qn('w:bookmarkEnd')):
        b.getparent().remove(b)


def find_table(pred):
    ts = [t for t in d.tables if pred(t)]
    assert len(ts) == 1, len(ts)
    return ts[0]


def clone_row_after(table, ref_row, values):
    new = copy.deepcopy(ref_row._tr)
    ref_row._tr.addnext(new)
    from docx.table import _Row
    row = _Row(new, table)
    for c, v in zip(row.cells, values):
        set_cell(c, v)
    return row


def add_par_after(ref_p, text):
    new = copy.deepcopy(ref_p._p)
    strip_bookmarks(new)
    ref_p._p.addnext(new)
    p = Paragraph(new, ref_p._parent)
    set_par_text(p, text)
    return p


def par_starting(prefix, style=None):
    ps = [p for p in d.paragraphs if p.text.startswith(prefix) and not is_toc(p) and (style is None or p.style.name == style)]
    assert len(ps) == 1, (prefix, len(ps))
    return ps[0]


# ---------- A. Trinh bay ----------
rep('TP. Hồ Chí Minh, tháng 11 năm 2026', 'TP. Hồ Chí Minh, tháng 12 năm 2026', 2)
rep('kho bí mật cục bộvà', 'kho bí mật cục bộ và')
rep('Thứ ba, Dự án', 'Thứ ba, dự án')
rep('định danh  làm căn cứ', 'định danh làm căn cứ')
rep('HKDF-SHA256  [4]', 'HKDF-SHA256 [4]')
rep('Xanh dương  – Xám', 'Xanh dương – Xám')

p = par_starting('      ◦   Bảo mật vé điện tử')
set_par_text(p, '◦   Bảo mật vé điện tử – Vé được ký số, mã QR thay đổi mỗi 30 giây, màn hình hiển thị vé bật cờ chặn chụp và quay màn hình, và dữ liệu lưu trên thiết bị soát vé được mã hóa.')
ref = par_starting('◦   Hiệu năng xác thực cục bộ')
p._p.remove(p._p.pPr) if p._p.pPr is not None else None
p._p.insert(0, copy.deepcopy(ref._p.pPr))
log.append('sua doan yeu cau phi chuc nang (xoa tab, dong bo thut le)')

# Doan lac trong MUC LUC -> cuoi muc 2.4.3 (truoc Heading 2.5)
stray = par_starting('Các ràng buộc chống trùng lặp và bảo toàn')
intro = par_starting('Cấu trúc của toàn bộ các bảng dữ liệu')
h25 = par_starting('2.5. Thiết kế giao diện người dùng', 'Heading 2')
if stray._p.pPr is not None:
    stray._p.remove(stray._p.pPr)
ppr = copy.deepcopy(intro._p.pPr)
kn = ppr.find(qn('w:keepNext'))
if kn is not None:
    ppr.remove(kn)
stray._p.insert(0, ppr)
h25._p.addprevious(stray._p)
log.append('chuyen doan "Cac rang buoc chong trung lap" tu MUC LUC ve cuoi 2.4.3')

# Bang 2.48
t48 = find_table(lambda t: t.rows[0].cells[0].text.strip() == 'Nhóm dữ liệu')
for r in t48.rows:
    c0 = r.cells[0].text
    if c0.startswith('Trạm dừng và lộ trình'):
        set_cell(r.cells[1], 'Dữ liệu khởi tạo của đề tài')
    if c0.startswith('Xe buýt, biển số'):
        set_cell(r.cells[1], 'Dữ liệu khởi tạo của đề tài')
        set_cell(r.cells[2], 'Minh họa')
    if c0.startswith('Tài khoản, vé, đơn hàng'):
        set_cell(r.cells[1], 'Phát sinh trong quá trình kiểm thử')
        set_cell(r.cells[2], 'Minh họa')
        set_cell(r.cells[3], 'Thanh toán qua cổng VNPAY môi trường sandbox (thử nghiệm) hoặc thanh toán mô phỏng; không phát sinh giao dịch tiền thật.')
log.append('Bang 2.48: dien o nguon trong, bo o lap "Du lieu Minh hoa", sua ghi chu VNPAY')

# ---------- B. VNPAY va mau thuan ----------
rep('hiển thị mã QR động chống chụp màn hình (FLAG_SECURE), soát vé ngoại tuyến',
    'thanh toán qua cổng VNPAY (môi trường sandbox), hiển thị mã QR động có bật cờ chặn chụp màn hình (FLAG_SECURE), soát vé ngoại tuyến')
p = par_starting('Kết quả đạt được: Hệ thống đã hoàn thiện')
rep('Hệ thống đã hoàn thiện đầy đủ luồng nghiệp vụ, nạp đủ danh mục',
    'Hệ thống đã cài đặt các luồng nghiệp vụ chính (mua vé và thanh toán qua VNPAY sandbox, phát hành vé ký số, soát vé ngoại tuyến, đồng bộ phát hiện quét trùng, hủy vé – hoàn tiền), nạp đủ danh mục')
rep('và vượt qua các bài kiểm thử tự động về mật mã, xác thực ngoại tuyến, TypeScript và build Web Admin. Đồ án đáp ứng các mục tiêu đề ra và có thể tiếp tục mở rộng kết nối cổng thanh toán thật, VNeID và đo kiểm quy mô lớn trong thực tế.',
    'và đạt 224/224 ca kiểm thử tự động (máy chủ 191, ứng dụng di động 27, Web quản trị 6) về mật mã, xác thực ngoại tuyến, thanh toán, TypeScript và build Web Admin. Đồ án đáp ứng các mục tiêu đề ra và có thể tiếp tục chuyển sang môi trường thanh toán thật, kết nối VNeID và đo kiểm quy mô lớn trong thực tế.')
rep('Hệ thống hỗ trợ đầy đủ các nghiệp vụ cốt lõi gồm', 'Hệ thống hỗ trợ các nghiệp vụ cốt lõi gồm')
rep('mua vé lượt hoặc vé tháng với thanh toán mô phỏng, hiển thị mã QR động chống chụp màn hình,',
    'mua vé lượt hoặc vé tháng với thanh toán qua cổng VNPAY (môi trường sandbox) hoặc thanh toán mô phỏng, hiển thị mã QR động có bật cờ chặn chụp màn hình,')
rep('có tiềm năng mở rộng kết nối cổng thanh toán thực tế, định danh VNeID',
    'có tiềm năng chuyển cổng thanh toán sang môi trường thật, kết nối định danh VNeID')
rep('chưa tích hợp định danh điện tử và thanh toán thật,',
    'chưa tích hợp định danh điện tử, thanh toán VNPAY mới chạy trên môi trường sandbox,')
rep('Mua vé lượt/vé tháng (thanh toán mô phỏng hoặc miễn phí 0 đồng)',
    'Mua vé lượt/vé tháng (thanh toán qua cổng VNPAY môi trường sandbox, thanh toán mô phỏng hoặc miễn phí 0 đồng)')
rep('modal thanh toán mô phỏng rõ phân cấp', 'modal thanh toán (VNPAY sandbox hoặc mô phỏng) rõ phân cấp')
rep('tạo đơn hàng chống trùng, thanh toán mô phỏng, ký số ECDSA P-256',
    'tạo đơn hàng chống trùng, thanh toán qua cổng VNPAY sandbox và thanh toán mô phỏng, ký số ECDSA P-256')
rep('mở ví vé QR động đổi mã mỗi 30 giây có chặn chụp màn hình (FLAG_SECURE) và tự tăng sáng',
    'mở ví vé QR động đổi mã mỗi 30 giây có bật cờ chặn chụp màn hình (FLAG_SECURE) và tự tăng sáng')
rep('quét camera ngoại tuyến kèm âm báo phản hồi và đồng bộ lượt quét khi có mạng.',
    'quét camera ngoại tuyến kèm âm báo phản hồi, cập nhật gói kiểm tra giữa phiên, tra cứu khẩn cấp theo CCCD/SĐT để xác nhận lên xe thủ công hoặc tạm khóa vé nghi vấn kèm lý do, và đồng bộ lượt quét khi có mạng.')

# UC 2.3
tuc = find_table(lambda t: len(t.rows) > 1 and t.cell(0, 1).text.strip() == 'UC-MuaVe-1.3')
rep('xem giá tạm tính, thực hiện thanh toán mô phỏng và nhận vé điện tử',
    'xem giá tạm tính, thanh toán qua cổng VNPAY (môi trường sandbox) hoặc thanh toán mô phỏng và nhận vé điện tử')
rep('4 Hệ thống hiển thị màn hình thanh toán mô phỏng với số tiền thực thu và hành khách xác nhận thanh toán thành công.',
    '4 Hệ thống hiển thị màn hình thanh toán với số tiền thực thu. Khi hành khách chọn Thanh toán qua VNPAY, ứng dụng mở trang thanh toán VNPAY trên trình duyệt; sau khi hành khách trả tiền, VNPAY gọi IPN về máy chủ, máy chủ kiểm tra chữ ký HMAC-SHA512 và số tiền rồi chuyển đơn hàng sang DaThanhToan, còn ứng dụng hỏi trạng thái đơn mỗi 3 giây. Hành khách cũng có thể chọn Thanh toán mô phỏng.')
rep('3a1. Hệ thống bỏ qua bước thanh toán mô phỏng và phát hành vé ngay.', '3a1. Hệ thống bỏ qua bước thanh toán và phát hành vé ngay.')
rep('4a. Hành khách chọn hủy hoặc giao dịch mô phỏng báo thất bại.',
    '4a. Hành khách hủy giao dịch trên trang VNPAY, giao dịch VNPAY không thành công hoặc giao dịch mô phỏng báo thất bại.')
rep('4a1. Hệ thống cập nhật trạng thái đơn hàng tương ứng và không phát hành vé.',
    '4a1. Với VNPAY, máy chủ nhận IPN có mã phản hồi khác 00, ghi giao dịch ThanhToan ở trạng thái ThatBai và giữ đơn hàng ở trạng thái ChoThanhToan. Hệ thống không phát hành vé.')
for r in tuc.rows:
    if r.cells[0].text.strip() == 'Luồng ngoại lệ':
        last = r.cells[1].paragraphs[-1]
        a = add_par_after(last, 'EF4 – Thông báo IPN không hợp lệ hoặc gửi lặp')
        b = add_par_after(a, '4c. Chữ ký sai, số tiền không khớp, không tìm thấy giao dịch hoặc giao dịch đã được xử lý trước đó.')
        add_par_after(b, '4c1. Máy chủ trả mã 97, 04, 01 hoặc 02 cho VNPAY và không cập nhật đơn hàng hay phát hành thêm vé.')
log.append('UC 2.3: them EF4 (IPN khong hop le/gui lap)')

# Ket luan, han che
rep('Toàn bộ các luồng cốt lõi từ mua vé mô phỏng,', 'Toàn bộ các luồng cốt lõi từ mua vé và thanh toán qua VNPAY sandbox,')
rep('sinh mã QR động TOTP 30 giây, chặn chụp màn hình, soát vé ngoại tuyến',
    'sinh mã QR động TOTP 30 giây, bật cờ chặn chụp màn hình, soát vé ngoại tuyến')
rep('và quản trị trên Web đều đã được cài đặt và kiểm chứng.',
    'và quản trị trên Web đều đã được cài đặt và kiểm thử; khả năng chặn chụp màn hình trên bản phát hành và quét trùng bằng hai điện thoại thật chưa được kiểm chứng (Bảng 3.3).')
rep('Tích hợp cổng thanh toán trực tuyến thực tế (VNPay, MoMo,…) kèm xác thực chữ ký Webhook/IPN;  Kết nối',
    'Chuyển cổng thanh toán VNPAY từ môi trường sandbox sang môi trường thật, bổ sung đối soát giao dịch với cổng thanh toán và API hoàn tiền tự động; Kết nối')
rep('xác thực qua VNeID, thẻ ngân hàng, ví điện tử và thanh toán đang ở mức mô phỏng;',
    'xác thực qua VNeID, thẻ ngân hàng, ví điện tử đang ở mức mô phỏng; thanh toán VNPAY mới chạy trên môi trường sandbox và chưa đối soát giao dịch tài chính với cổng thanh toán;')
rep('chưa có báo cáo lượt đi theo Điều 3, Điều 4 và tuyến tính phí phục vụ quyết toán.',
    'chưa có báo cáo lượt đi theo Điều 3, Điều 4 và tuyến tính phí phục vụ quyết toán; thao tác tra cứu khẩn cấp chưa được ghi nhật ký riêng cho từng lần tra cứu.')

# Bang 2.15 NguoiDung: them cccdMaHoa, cccdBam
tnd = find_table(lambda t: t.rows[0].cells[0].text.strip() == 'Tên cột' and any(r.cells[0].text.strip() == 'matKhauBam' for r in t.rows))
rc = [r for r in tnd.rows if r.cells[0].text.strip() == 'cccd'][0]
set_cell(rc.cells[2], 'Bản rõ cũ; để trống khi số CCCD đã được mã hóa')
r1 = clone_row_after(tnd, rc, ['cccdMaHoa', 'varbinary(256)', 'Số CCCD mã hóa AES-256-GCM'])
clone_row_after(tnd, r1, ['cccdBam', 'binary(32)', 'Giá trị băm HMAC-SHA256 của số CCCD; duy nhất khi khác NULL, dùng tra cứu khớp chính xác'])
log.append('Bang 2.15: them cccdMaHoa, cccdBam')

# Bang moi CauHinhCongThanhToan (sau Bang 2.35 SuKienThanhToan) + danh so lai 2.36..2.48 -> 2.37..2.49
for p in all_pars():
    if is_toc(p):
        continue
    for n in range(48, 35, -1):
        while f'Bảng 2.{n}' in p.text:
            assert replace_in_par(p, f'Bảng 2.{n}', f'Bảng 2.@{n+1}')
for p in all_pars():
    while 'Bảng 2.@' in p.text:
        replace_in_par(p, 'Bảng 2.@', 'Bảng 2.')
log.append('danh so lai Bang 2.36-2.48 -> 2.37-2.49 (caption + tham chieu trong van ban)')

cap35 = par_starting('Bảng 2.35: Cấu trúc bảng SuKienThanhToan', 'DanhMucBang')
tsk = find_table(lambda t: t.rows[0].cells[0].text.strip() == 'Tên cột' and any(r.cells[0].text.strip() == 'maSuKienCong' for r in t.rows))
newcap = copy.deepcopy(cap35._p)
strip_bookmarks(newcap)
newtbl = copy.deepcopy(tsk._tbl)
tsk._tbl.addnext(newcap)
newcap.addnext(newtbl)
set_par_text(Paragraph(newcap, cap35._parent), 'Bảng 2.36: Cấu trúc bảng CauHinhCongThanhToan')
from docx.table import Table
nt = Table(newtbl, tsk._parent)
rows = [
    ('id', 'int', 'Khóa chính, tự tăng'),
    ('maCong', 'varchar(30)', 'Duy nhất; mã cổng thanh toán (VNPAY)'),
    ('maWebsite', 'varchar(20)', 'Mã website do cổng cấp (vnp_TmnCode)'),
    ('urlThanhToan', 'nvarchar(300)', 'Địa chỉ trang thanh toán của cổng, bắt buộc https'),
    ('urlTraVe', 'nvarchar(300)', 'Return URL: trang báo kết quả cho hành khách'),
    ('urlIpn', 'nvarchar(300)', 'IPN URL: địa chỉ cổng gọi về máy chủ để xác nhận kết quả'),
    ('biMatMaHoa', 'varbinary(512)', 'Chuỗi bí mật tạo chữ ký (vnp_HashSecret) mã hóa AES-256-GCM'),
    ('phienBanApi', 'varchar(10)', 'Mặc định 2.1.0'),
    ('moiTruong', 'varchar(10)', 'Sandbox / Production'),
    ('trangThai', 'bit', 'Mặc định 1'),
    ('ngayCapNhat', 'datetime2(3)', ''),
]
data_rows = list(nt.rows)[1:]
while len(data_rows) < len(rows):
    clone_row_after(nt, data_rows[-1], ['', '', ''])
    data_rows = list(nt.rows)[1:]
for r in data_rows[len(rows):]:
    r._tr.getparent().remove(r._tr)
for r, v in zip(list(nt.rows)[1:], rows):
    for c, x in zip(r.cells, v):
        set_cell(c, x)
for r in list(nt.rows)[:-1]:
    for c in r.cells:
        for p in c.paragraphs:
            p.paragraph_format.keep_with_next = True
log.append('them Bang 2.36 CauHinhCongThanhToan')

# Bang 2.47 (cu 2.46): them 2 dong
tbm = find_table(lambda t: t.rows[0].cells[0].text.strip() == 'Thành phần')
lr = tbm.rows[-1]
r1 = clone_row_after(tbm, lr, [
    'Chuỗi bí mật VNPAY (vnp_HashSecret)',
    'Kẻ tấn công tạo được thông báo IPN có chữ ký hợp lệ để đánh dấu đơn hàng đã thanh toán.',
    'Nạp từ kho bí mật cấu hình (.NET user-secrets) khi máy chủ khởi động và lưu trong bảng CauHinhCongThanhToan dưới dạng mã hóa AES-256-GCM, không ghi trong mã nguồn hay script SQL. Máy chủ kiểm tra chữ ký HMAC-SHA512 và số tiền của mọi IPN; trang Return chỉ hiển thị kết quả, không cập nhật CSDL.'])
clone_row_after(tbm, r1, [
    'Bí mật TOTP trong ví vé của hành khách',
    'Người chiếm được điện thoại đã mở khóa có thể sinh mã QR hợp lệ của vé thuộc tài khoản đó.',
    'Lưu bằng SecureStore (mã hóa bởi Android Keystore) để ví vé vẫn hiển thị khi mất mạng; mỗi vé có bí mật riêng nên chỉ ảnh hưởng vé của tài khoản đó; nhân viên hoặc quản trị viên có thể tạm khóa vé nghi vấn.'])
log.append('Bang 2.47 (cu 2.46): them dong vnp_HashSecret va bi mat TOTP tren may hanh khach')

# Bang 3.1
t31 = find_table(lambda t: t.rows[0].cells[0].text.strip() == 'Hạng mục')
gv = [r for r in t31.rows if r.cells[0].text.startswith('Unit Test giá vùng')][0]
r1 = clone_row_after(t31, gv, ['Unit Test mã hóa và che số CCCD (C1ToC5UnitTests)',
    'Mã hóa – giải mã số CCCD bằng AES-256-GCM với nonce ngẫu nhiên, giá trị băm tra cứu ổn định và phân biệt giữa các số, che số CCCD/SĐT đúng định dạng.', '3/3 ca đạt.'])
clone_row_after(t31, r1, ['Unit Test chữ ký VNPAY (VnPayChuKyUnitTests)',
    'Tạo chuỗi ký sắp xếp theo tên tham số, bỏ qua vnp_SecureHash và tham số rỗng; đối chiếu chữ ký HMAC-SHA512 với một triển khai độc lập; từ chối khi tham số bị sửa hoặc thêm, sai chuỗi bí mật hoặc thiếu chữ ký.', '8/8 ca đạt.'])
rep('soát vé online/offline, đồng bộ chống trùng, cache fallback.',
    'soát vé online/offline, đồng bộ chống trùng, cache fallback, thanh toán VNPAY (tạo URL, IPN thành công phát hành vé và gọi lại trả mã 02, IPN thất bại, sai số tiền/chữ ký/mã giao dịch, trang Return – 6 ca).')
rep('60/60 ca đạt.', '66/66 ca đạt.')
rep('chạy kiểm thử thuật toán soát vé ngoại tuyến 5 lớp cùng thông báo (node --test tests/*.test.mjs).',
    'chạy kiểm thử thuật toán soát vé ngoại tuyến 5 lớp, thông báo và thống kê thời gian xác thực (node --test tests/*.test.mjs).')
rep('Không lỗi kiểu; 24/24 ca đạt.', 'Không lỗi kiểu; 27/27 ca đạt.')
rep('(Server 174/174, Client 24/24, Admin 6/6; lưu bằng chứng tại Server_2026-12-08.trx và Client_2026-12-08.tap)',
    '(Server 191/191, Client 27/27, Admin 6/6; lưu bằng chứng tại Server_2026-12-09.trx và Client_2026-12-09.tap)')
rep('204/204 ca đạt (100%).', '224/224 ca đạt (100%).')
rep('Bảng 3.2 trình bày 16 trường hợp kiểm thử', 'Bảng 3.2 trình bày 17 trường hợp kiểm thử')
rep('hủy vé – hoàn tiền và kiểm soát truy cập (toàn bộ nhật ký chạy 204 ca',
    'hủy vé – hoàn tiền, thanh toán VNPAY sandbox và kiểm soát truy cập (toàn bộ nhật ký chạy 224 ca')

# Bang 3.2: TC-17
ttc = find_table(lambda t: t.rows[0].cells[0].text.strip() == 'Mã TC')
clone_row_after(ttc, ttc.rows[-1], ['TC-17', 'Thanh toán VNPAY sandbox và xử lý IPN',
    'Ngày 09/12/2026, qua đường hầm ngrok: thanh toán thẻ NCB thử nghiệm (đơn 20347), hủy giao dịch trên trang VNPAY (đơn 20348), gửi lại IPN đã xử lý của đơn 20347',
    'Mã 00: đơn DaThanhToan và phát hành 1 vé; mã 24: ThanhToan ThatBai, đơn giữ ChoThanhToan; gửi lại: trả RspCode 02, không phát hành thêm vé',
    'VNPAY tự gọi IPN cho cả hai giao dịch trước khi chuyển về trang Return; kết quả đúng như mong đợi ở cả 3 trường hợp', 'Pass'])
log.append('Bang 3.1: 224/224, them 2 dong unit test; Bang 3.2: them TC-17')

# Tu viet tat: IPN
tab = find_table(lambda t: t.rows[0].cells[0].text.strip() == 'Từ viết tắt')
hsm = [r for r in tab.rows if r.cells[0].text.strip() == 'HSM'][0]
clone_row_after(tab, hsm, ['IPN', 'Thông báo kết quả thanh toán tức thời từ cổng thanh toán'])

# ---------- C. Chuc nang quan tri ----------
rep('Quản lý tuyến xe, lộ trình, trạm dừng, phương tiện (in QR dán xe), chuyến xe, biểu giá và tài khoản',
    'Quản lý tuyến xe, lộ trình hai chiều (Đi/Về) theo phiên bản hiệu lực, trạm dừng, phương tiện (in QR dán xe), thiết bị soát vé, chuyến xe (khởi tạo chuyến ngày mới), biểu giá và tài khoản (khóa/mở khóa)')
rep('Duyệt hồ sơ ưu tiên, xử lý cảnh báo gian lận quét trùng,',
    'Duyệt hồ sơ ưu tiên, tạm khóa và mở khóa vé kèm lý do, xử lý cảnh báo gian lận quét trùng,')

p487 = par_starting('Ở chức năng giá vé theo vùng và hủy vé – hoàn tiền')
pv = add_par_after(p487, 'Ở chức năng thanh toán, máy chủ bổ sung các API POST /api/ThanhToan/vnpay/tao-url (kiểm tra chủ đơn, trạng thái ChoThanhToan và hạn đơn, tạo bản ghi ThanhToan ở trạng thái KhoiTao, ký tham số bằng HMAC-SHA512 với hạn thanh toán tối đa 15 phút), GET /api/ThanhToan/vnpay-ipn (kiểm tra chữ ký, mã giao dịch và số tiền, chống xử lý trùng bằng bảng SuKienThanhToan; mã 00 thì chuyển đơn sang DaThanhToan và phát hành vé, mã khác thì ghi giao dịch ThatBai), GET /api/ThanhToan/vnpay-return (trang kết quả cho hành khách, chỉ kiểm tra chữ ký, không cập nhật CSDL) và GET /api/ThanhToan/trang-thai. Cấu hình cổng lưu trong bảng CauHinhCongThanhToan. Ứng dụng hành khách bổ sung nút "Thanh toán qua VNPAY" mở trang thanh toán trên trình duyệt và hỏi trạng thái đơn mỗi 3 giây. Hệ thống đã được thử với merchant sandbox của VNPAY qua đường hầm ngrok (TC-17, Bảng 3.2).')
add_par_after(pv, 'Ở phân hệ quản trị vận hành, Web Admin cho phép quản lý lộ trình theo hai chiều Đi/Về; mỗi lần thay đổi danh sách trạm tạo một phiên bản lộ trình mới (phienBan tăng dần), phiên bản đang hiệu lực được đóng tại thời điểm phiên bản mới bắt đầu và máy chủ từ chối khoảng hiệu lực chồng lấn. Nút "Khởi tạo ngày mới" trên trang Chuyến xe, trong một giao dịch, chuyển các chuyến đang chạy sang HoanThanh, kết thúc các phiên soát vé còn mở của chúng và tạo chuyến mới cho từng cặp tuyến – chiều. Quản trị viên khai báo, sửa và bật/tắt thiết bị soát vé, khóa hoặc mở khóa tài khoản người dùng, tạm khóa vé nghi vấn và mở khóa lại sau khi đối soát; thao tác tạm khóa và mở khóa vé bắt buộc nhập lý do và được ghi vào bảng NhatKyThuHoiVe, chỉ mở khóa được vé đang TamKhoa và còn hạn.')
log.append('3.2: them 2 doan VNPAY va quan tri van hanh')

for t in d.tables:
    if len(t.rows) > 1:
        for c in t.rows[0].cells:
            for p in c.paragraphs:
                p.paragraph_format.keep_with_next = True
for p in d.paragraphs:
    if p.style.name == 'DanhMucBang' and p._p.getnext() is not None and p._p.getnext().tag == qn('w:tbl'):
        p.paragraph_format.keep_with_next = True
log.append('giu dong tieu de moi bang di cung dong ke tiep; chu thich bang di cung bang')
for p in d.paragraphs:
    if p.style.name == 'DanhMucBang':
        n = p._p.getnext()
        if n is not None and n.tag == qn('w:p') and not ''.join(n.itertext()).strip() and n.find('.//' + qn('w:br')) is not None:
            n.getparent().remove(n)
            log.append('xoa ngat trang thua giua chu thich va bang: ' + p.text[:40])
d.save(DST)
print('\n'.join(log))
