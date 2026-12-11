import copy, os, re, sys
import docx
from docx.shared import Cm
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.table import Table
from PIL import Image

SRC, DST = sys.argv[1], sys.argv[2]
DG = r'E:\Project\DATN_NguyenPhuocThinh_1150070040\word\diagrams'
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
        if old in p.text:
            assert replace_in_par(p, old, new)
            n += 1
    assert n == count, (old, n)
    log.append('thay: ' + new[:70])


def set_par_text(p, text):
    runs = p.runs
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)


def strip_bm(el):
    for b in el.findall('.//' + qn('w:bookmarkStart')) + el.findall('.//' + qn('w:bookmarkEnd')):
        b.getparent().remove(b)


def cap(prefix):
    ps = [p for p in d.paragraphs if p.style.name == 'DanhMucSoDo' and p.text.startswith(prefix)]
    assert len(ps) == 1, prefix
    return ps[0]


def fit(img, maxw=15.6, maxh=21.5):
    w, h = Image.open(img).size
    return min(maxw, maxh * w / h)


def put_image(pimg, img):
    for r in pimg.findall(qn('w:r')):
        pimg.remove(r)
    path = os.path.join(DG, img)
    Paragraph(pimg, d._body).add_run().add_picture(path, width=Cm(fit(path)))


def replace_fig(prefix, img, title=None):
    c = cap(prefix)
    put_image(c._p.getprevious(), img)
    if title:
        label = re.match(r'Sơ đồ 2\.\d+\. ', c.text).group(0)
        set_par_text(c, label + title)
    log.append(f'thay hinh {prefix} -> {img}')
    return c


TPL_IMG = copy.deepcopy(cap('Sơ đồ 2.5. ')._p.getprevious())
TPL_CAP = copy.deepcopy(cap('Sơ đồ 2.5. ')._p)


def add_fig_after(el, img, title):
    pimg = copy.deepcopy(TPL_IMG)
    strip_bm(pimg)
    el.addnext(pimg)
    put_image(pimg, img)
    pc = copy.deepcopy(TPL_CAP)
    strip_bm(pc)
    pimg.addnext(pc)
    set_par_text(Paragraph(pc, d._body), 'Sơ đồ 2.@. ' + title)
    log.append(f'chen hinh moi {img}: {title}')
    return pc


# ---- So do: thay va chen ----
replace_fig('Sơ đồ 2.2. ', 'Hinh_2_01_UseCase_TongQuat.png')
c25 = replace_fig('Sơ đồ 2.5. ', 'Hinh_2_04_Activity_MuaVe_KySo.png')
add_fig_after(c25._p, 'Hinh_Activity_ThanhToan_VNPAY.png', 'Hoạt động (Activity) quy trình thanh toán qua VNPAY')
c212 = replace_fig('Sơ đồ 2.12. ', 'Hinh_2_13_Seq_MuaVe_KySo.png')
add_fig_after(c212._p, 'Hinh_Seq_ThanhToan_VNPAY.png', 'Tuần tự (Sequence) quy trình thanh toán qua VNPAY')
e1 = replace_fig('Sơ đồ 2.25. ', 'Hinh_ERD_1_NguoiDung_DinhDanh.png', 'Thực thể kết hợp (ERD) – nhóm người dùng và định danh')
e2 = replace_fig('Sơ đồ 2.26. ', 'Hinh_ERD_2_DonHang_ThanhToan_Ve_xoay.png', 'Thực thể kết hợp (ERD) – nhóm đơn hàng, thanh toán và vé')
e3 = add_fig_after(e2._p, 'Hinh_ERD_3_MangLuoi_GiaVung.png', 'Thực thể kết hợp (ERD) – nhóm mạng lưới tuyến và giá vùng')
add_fig_after(e3, 'Hinh_ERD_4_SoatVe_DongBo_xoay.png', 'Thực thể kết hợp (ERD) – nhóm soát vé và đồng bộ')
k1 = replace_fig('Sơ đồ 2.27. ', 'Hinh_Class_1_NguoiDung_DinhDanh.png', 'Lớp (Class Diagram) – nhóm người dùng và định danh')
k2 = replace_fig('Sơ đồ 2.28. ', 'Hinh_Class_2_DonHang_ThanhToan_Ve_xoay.png', 'Lớp (Class Diagram) – nhóm đơn hàng, thanh toán và vé')
k3 = add_fig_after(k2._p, 'Hinh_Class_3_MangLuoi_GiaVung.png', 'Lớp (Class Diagram) – nhóm mạng lưới tuyến và giá vùng')
add_fig_after(k3, 'Hinh_Class_4_SoatVe_DongBo_xoay.png', 'Lớp (Class Diagram) – nhóm soát vé và đồng bộ')

# ---- Danh so lai So do ----
caps = [p for p in d.paragraphs if p.style.name == 'DanhMucSoDo' and re.match(r'Sơ đồ 2\.(\d+|@)\. ', p.text)]
old2new = {}
for k, p in enumerate(caps, 1):
    m = re.match(r'Sơ đồ 2\.(\d+|@)\. ', p.text)
    if m.group(1) != '@':
        old2new[int(m.group(1))] = k
    title = p.text[m.end():]
    runs = p.runs
    if len(runs) < 2:
        r1 = copy.deepcopy(runs[0]._r)
        runs[0]._r.addnext(r1)
        runs = p.runs
    runs[0].text = f'Sơ đồ 2.{k}. '
    runs[0].bold = True
    runs[1].text = title
    runs[1].bold = None
    for r in runs[2:]:
        r._r.getparent().remove(r._r)
num = {p.text.split('. ', 1)[1]: int(re.match(r'Sơ đồ 2\.(\d+)', p.text).group(1)) for p in caps}
log.append(f'danh so lai {len(caps)} so do chuong 2')


def n(title):
    ks = [v for t, v in num.items() if t.startswith(title)]
    assert len(ks) == 1, title
    return ks[0]


rep('được mô tả bằng sơ đồ hoạt động từ Sơ đồ 2.3 đến Sơ đồ 2.9.',
    f'được mô tả bằng sơ đồ hoạt động từ Sơ đồ 2.{n("Hoạt động (Activity) chức năng đăng nhập")} đến Sơ đồ 2.{n("Hoạt động (Activity) quy trình hủy vé")}.')
rep('được mô tả từ Sơ đồ 2.10 đến Sơ đồ 2.18.',
    f'được mô tả từ Sơ đồ 2.{n("Tuần tự (Sequence) chức năng đăng nhập")} đến Sơ đồ 2.{n("Tuần tự (Sequence) quy trình hủy vé")}.')
rep('Ba tác nhân Hành khách, Nhân viên soát vé, Quản trị viên và các ca sử dụng chính được thể hiện trong Sơ đồ 2.2.',
    'Ba tác nhân Hành khách, Nhân viên soát vé, Quản trị viên, tác nhân bên ngoài Cổng thanh toán VNPAY và các ca sử dụng chính được thể hiện trong Sơ đồ 2.2.')
ea, eb, ec, ed = (n('Thực thể kết hợp (ERD) – nhóm ' + x) for x in ('người dùng', 'đơn hàng', 'mạng lưới', 'soát vé'))
ka, kb, kc, kd = (n('Lớp (Class Diagram) – nhóm ' + x) for x in ('người dùng', 'đơn hàng', 'mạng lưới', 'soát vé'))
p = next(p for p in d.paragraphs if p.text.startswith('Sơ đồ thực thể kết hợp được chia thành hai nhóm'))
set_par_text(p, f'Sơ đồ thực thể kết hợp gồm đủ 34 bảng của CSDL SmartBusDb, chia thành bốn nhóm: người dùng và định danh (Sơ đồ 2.{ea}), đơn hàng, thanh toán và vé (Sơ đồ 2.{eb}), mạng lưới tuyến và giá vùng (Sơ đồ 2.{ec}), soát vé và đồng bộ (Sơ đồ 2.{ed}). Mỗi bảng hiển thị khóa chính (PK), khóa ngoại (FK), cột duy nhất (UQ) và các cột chính; bảng vẽ nét đứt thuộc nhóm khác, chỉ hiển thị khóa để thể hiện quan hệ. Quan hệ dùng ký hiệu chân chim: phía bảng cha là một, hoặc không/một khi khóa ngoại cho phép NULL; phía bảng con là không/nhiều, hoặc không/một khi khóa ngoại là duy nhất. Sơ đồ 2.{eb} và Sơ đồ 2.{ed} được xoay ngang để đủ cỡ chữ khi in. Cấu trúc đầy đủ của từng bảng được trình bày ở mục 2.4.3.')
p = next(p for p in d.paragraphs if p.text.startswith('Sơ đồ 2.27 mô tả các lớp'))
set_par_text(p, f'Sơ đồ lớp được chia theo bốn nhóm như sơ đồ thực thể kết hợp (Sơ đồ 2.{ka} – Sơ đồ 2.{kd}). Tên và kiểu thuộc tính đúng như lớp thực thể C# trong thư mục Server/Entities; ngăn phương thức liệt kê các phương thức nghiệp vụ của service hoặc API thao tác trên lớp đó; bội số của quan hệ suy ra từ khóa ngoại trong CSDL. Sơ đồ 2.{kb} và Sơ đồ 2.{kd} được xoay ngang.')
log.append('viet lai doan dan 2.4.1 va 2.4.2')

# ---- Bang UC thanh toan VNPAY ----
uc23 = next(t for t in d.tables if len(t.rows) > 1 and t.cell(0, 1).text.strip() == 'UC-MuaVe-1.3')
cap23 = Paragraph(uc23._tbl.getprevious(), d._body)
assert cap23.text.startswith('Bảng 2.3:')
for p in all_pars():
    if is_toc(p):
        continue
    for k in range(49, 3, -1):
        while f'Bảng 2.{k}' in p.text:
            assert replace_in_par(p, f'Bảng 2.{k}', f'Bảng 2.@{k + 1}')
for p in all_pars():
    while 'Bảng 2.@' in p.text:
        replace_in_par(p, 'Bảng 2.@', 'Bảng 2.')
log.append('danh so lai Bang 2.4-2.49 -> 2.5-2.50')

newcap = copy.deepcopy(cap23._p)
strip_bm(newcap)
newtbl = copy.deepcopy(uc23._tbl)
uc23._tbl.addnext(newcap)
newcap.addnext(newtbl)
set_par_text(Paragraph(newcap, d._body), 'Bảng 2.4: Đặc tả use case thanh toán đơn hàng qua cổng VNPAY')
nt = Table(newtbl, d._body)
UC = {
    'Mã use case': ['UC-ThanhToanVNPAY-1.5'],
    'Tên use case': ['Thanh toán đơn hàng qua cổng VNPAY (môi trường sandbox)'],
    'Mô tả': ['Hành khách thanh toán đơn vé đang chờ thanh toán qua cổng VNPAY. Máy chủ tạo liên kết thanh toán có chữ ký, nhận thông báo kết quả (IPN) từ VNPAY để cập nhật đơn hàng và phát hành vé.'],
    'Tác nhân': ['Hành khách (chính), Cổng thanh toán VNPAY (phụ)'],
    'Mức độ ưu tiên': ['Ưu tiên cao'],
    'Điểm kích hoạt': ['Hành khách bấm "Thanh toán qua VNPAY" trên màn hình thanh toán của đơn hàng.'],
    'Điều kiện tiên quyết': ['•  Hành khách đã đăng nhập và có đơn hàng của chính mình ở trạng thái ChoThanhToan, còn hạn, số tiền lớn hơn 0 đồng.',
                             '•  Máy chủ đã nạp cấu hình cổng (bảng CauHinhCongThanhToan) và địa chỉ IPN truy cập được từ Internet.'],
    'Điều kiện sau cùng': ['•  Giao dịch ThanhToan được ghi nhận ThanhCong hoặc ThatBai; mỗi thông báo IPN được lưu một lần trong SuKienThanhToan.',
                           '•  Khi thành công, đơn hàng chuyển sang DaThanhToan và vé được phát hành vào ví hành khách.'],
    'Luồng chính': ['1 Hành khách bấm Thanh toán qua VNPAY.',
                    '2 Ứng dụng gọi POST /api/ThanhToan/vnpay/tao-url; máy chủ kiểm tra chủ đơn, trạng thái, hạn đơn và số tiền, tạo bản ghi ThanhToan ở trạng thái KhoiTao.',
                    '3 Máy chủ sắp xếp tham số, ký HMAC-SHA512 bằng chuỗi bí mật vnp_HashSecret và trả URL thanh toán có hạn tối đa 15 phút.',
                    '4 Ứng dụng mở URL trên trình duyệt; hành khách chọn ngân hàng, nhập thẻ và OTP trên trang VNPAY.',
                    '5 VNPAY gọi GET /api/ThanhToan/vnpay-ipn; máy chủ kiểm tra chữ ký, mã giao dịch, số tiền và trạng thái xử lý.',
                    '6 Với mã phản hồi 00, máy chủ ghi ThanhToan ThanhCong, chuyển đơn sang DaThanhToan, phát hành vé và trả RspCode 00 cho VNPAY.',
                    '7 VNPAY chuyển hành khách về trang Return; ứng dụng gọi GET /api/ThanhToan/trang-thai mỗi 3 giây và mở ví vé khi đơn đã thanh toán.'],
    'Luồng thay thế': ['AF1 – Hành khách hủy giao dịch hoặc thanh toán không thành công',
                       '5a. VNPAY gọi IPN với mã phản hồi khác 00 (ví dụ mã 24 khi khách hủy giao dịch).',
                       '5a1. Máy chủ ghi ThanhToan ThatBai, giữ đơn ở trạng thái ChoThanhToan, không phát hành vé và trả RspCode 00 (đã nhận thông báo).',
                       '→ Hành khách có thể thanh toán lại khi đơn còn hạn.'],
    'Luồng ngoại lệ': ['EF1 – Đơn hàng không hợp lệ',
                       '2a. Đơn không thuộc hành khách, không ở trạng thái ChoThanhToan, đã hết hạn hoặc số tiền bằng 0.',
                       '2a1. Máy chủ từ chối tạo URL; ứng dụng hiển thị thông báo lỗi.',
                       'EF2 – Thông báo IPN không hợp lệ hoặc gửi lặp',
                       '5b. Sai chữ ký, không tìm thấy giao dịch, sai số tiền hoặc giao dịch đã được xử lý.',
                       '5b1. Máy chủ trả mã 97, 01, 04 hoặc 02 và không cập nhật đơn hàng.'],
    'Quy tắc nghiệp vụ': ['BR-VNPAY-01: Chỉ thông báo IPN có chữ ký hợp lệ mới được cập nhật đơn hàng; trang Return chỉ hiển thị kết quả, không ghi CSDL.',
                          'BR-VNPAY-02: Mỗi đơn chỉ phát hành vé một lần dù VNPAY gửi lại IPN nhiều lần.',
                          'BR-VNPAY-03: Chuỗi bí mật vnp_HashSecret không có trong mã nguồn; trong CSDL được lưu dạng mã hóa AES-256-GCM.'],
    'Yêu cầu nghiệp vụ': ['NFR-VNPAY-01: Hạn thanh toán của URL không quá 15 phút và không vượt hạn đơn hàng.',
                          'NFR-VNPAY-02: Ứng dụng cập nhật trạng thái đơn trong khoảng 3 giây sau khi máy chủ nhận IPN.'],
}
for r in nt.rows:
    key = r.cells[0].text.strip()
    lines = UC[key]
    cell = r.cells[1]
    ps = cell.paragraphs
    while len(ps) < len(lines):
        new = copy.deepcopy(ps[-1]._p)
        ps[-1]._p.addnext(new)
        ps = cell.paragraphs
    for p in ps[len(lines):]:
        p._p.getparent().remove(p._p)
    for p, t in zip(cell.paragraphs, lines):
        set_par_text(p, t)
log.append('them Bang 2.4 UC thanh toan VNPAY')

rep('Các ca sử dụng chính được đặc tả chi tiết từ Bảng 2.1 đến Bảng 2.12.', 'Các ca sử dụng chính được đặc tả chi tiết từ Bảng 2.1 đến Bảng 2.12.', 1)
rep('Hành khách cũng có thể chọn Thanh toán mô phỏng.', 'Hành khách cũng có thể chọn Thanh toán mô phỏng. Luồng VNPAY được đặc tả ở Bảng 2.4.')

# DonHang.tongThanhToan: decimal(19,2) (cot tinh toan)
tdh = next(t for t in d.tables if t.rows[0].cells[0].text.strip() == 'Tên cột' and any(r.cells[0].text.strip() == 'tongThanhToan' for r in t.rows))
r = next(r for r in tdh.rows if r.cells[0].text.strip() == 'tongThanhToan')
set_par_text(r.cells[1].paragraphs[0], 'decimal(19,2)')
log.append('DonHang.tongThanhToan -> decimal(19,2)')

for t in d.tables:
    if len(t.rows) > 1:
        for c in t.rows[0].cells:
            for p in c.paragraphs:
                p.paragraph_format.keep_with_next = True
for p in d.paragraphs:
    if p.style.name == 'DanhMucBang' and p._p.getnext() is not None and p._p.getnext().tag == qn('w:tbl'):
        p.paragraph_format.keep_with_next = True

d.save(DST)
print('\n'.join(log))
print('map so do cu->moi:', old2new)
