import copy, re, sys, os
import docx
from docx.shared import Cm
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

SRC, DST = sys.argv[1], sys.argv[2]
SS = r'E:\Project\DATN_NguyenPhuocThinh_1150070040\word\screenshots'
d = docx.Document(SRC)
log = []


def P():
    return d.paragraphs


def find(pred, what):
    ps = [p for p in P() if pred(p)]
    assert len(ps) == 1, (what, len(ps))
    return ps[0]


def cap(prefix):
    return find(lambda p: p.style.name == 'DanhMucHinh' and p.text.startswith(prefix), prefix)


def strip_bm(el):
    for b in el.findall('.//' + qn('w:bookmarkStart')) + el.findall('.//' + qn('w:bookmarkEnd')):
        b.getparent().remove(b)


IMG_TPL = cap('Hình 3.1. ')._p.getprevious()
CAP_TPL = cap('Hình 3.1. ')._p


def make_figure(after_el, img, width_cm, caption):
    pimg = copy.deepcopy(IMG_TPL)
    strip_bm(pimg)
    for r in pimg.findall(qn('w:r')):
        pimg.remove(r)
    after_el.addnext(pimg)
    Paragraph(pimg, d._body).add_run().add_picture(os.path.join(SS, img), width=Cm(width_cm))
    pcap = copy.deepcopy(CAP_TPL)
    strip_bm(pcap)
    pimg.addnext(pcap)
    pc = Paragraph(pcap, d._body)
    label, rest = caption.split('. ', 1)
    pc.runs[0].text = label + '. '
    pc.runs[1].text = rest
    for r in pc.runs[2:]:
        r._r.getparent().remove(r._r)
    log.append(f'chen {img} ({width_cm} cm): {caption[:60]}')
    return pcap


def replace_placeholder(prefix, figs):
    ph = find(lambda p: p.text.startswith('[Chèn ảnh: ' + prefix), prefix)
    el = ph._p
    for f in figs:
        el = make_figure(el, *f)
    ph._p.getparent().remove(ph._p)


def insert_after_caption(prefix, figs):
    el = cap(prefix)._p
    for f in figs:
        el = make_figure(el, *f)


# Hinh 3.5: thay anh cu bang App_05 moi
c35 = cap('Hình 3.5. ')
pimg = c35._p.getprevious()
for r in pimg.findall(qn('w:r')):
    pimg.remove(r)
Paragraph(pimg, d._body).add_run().add_picture(os.path.join(SS, 'App_05_MuaVeTinhPhi.png'), width=Cm(5.8))
log.append('thay anh Hinh 3.5 bang App_05_MuaVeTinhPhi.png (ban chup lai)')

PH = 5.8
replace_placeholder('Màn hình chi tiết tuyến', [
    ('App_10_ChiTietTuyen_ChonChang.png', PH, 'Hình 3.x. Chi tiết tuyến tính phí: chọn chiều, điểm lên – điểm xuống và giá tạm tính theo vùng'),
])
replace_placeholder('Màn hình hủy vé', [
    ('Word_HuyVe_3anh.png', 15.6, 'Hình 3.x. Hủy vé và yêu cầu hoàn tiền: vé có chặng và nút Hủy vé (trái), biểu mẫu tài khoản nhận hoàn tiền (giữa), danh sách yêu cầu hoàn tiền (phải)'),
    ('App_14_ViVe_NgoaiTuyen.png', PH, 'Hình 3.x. Ví vé vẫn hiển thị mã QR động khi điện thoại hành khách mất mạng'),
    ('Word_VNPAY_App.png', 11.5, 'Hình 3.x. Thanh toán qua VNPAY trên ứng dụng: màn hình thanh toán (trái), ví vé sau khi thanh toán thành công (phải)'),
    ('Word_VNPAY_Web.png', 15.6, 'Hình 3.x. Trang thanh toán VNPAY sandbox: chọn phương thức (trái), nhập thẻ NCB thử nghiệm (phải)'),
    ('Word_VNPAY_Return.png', 9.0, 'Hình 3.x. Trang kết quả (Return) của SmartBus sau khi thanh toán VNPAY thành công'),
])
AW = 15.6
replace_placeholder('Web Admin – Trang Yêu cầu hoàn tiền', [
    ('Admin_06_YeuCauHoanTien.png', AW, 'Hình 3.x. Web Admin – Danh sách yêu cầu hoàn tiền'),
    ('Admin_07_HoanTien_ChiTiet.png', AW, 'Hình 3.x. Web Admin – Chi tiết xử lý yêu cầu hoàn tiền'),
    ('Admin_08_BieuGia_PhanTramHoan.png', AW, 'Hình 3.x. Web Admin – Biểu giá với cột % hoàn khi hủy'),
    ('Admin_09_NguoiDung_CheSo.png', AW, 'Hình 3.x. Web Admin – Tài khoản: số điện thoại hiển thị dạng che và nút khóa tài khoản'),
    ('Admin_10_ThietBiSoatVe.png', AW, 'Hình 3.x. Web Admin – Quản lý thiết bị soát vé'),
    ('Admin_11_Ve_MoKhoa.png', AW, 'Hình 3.x. Web Admin – Vé điện tử: tạm khóa và mở khóa vé'),
    ('Admin_12_ChuyenXe_KhoiTaoNgayMoi.png', AW, 'Hình 3.x. Web Admin – Khởi tạo chuyến ngày mới'),
    ('Admin_14_LoTrinh_HaiChieu.png', AW, 'Hình 3.x. Web Admin – Lộ trình hai chiều (lượt đi, lượt về) theo phiên bản'),
    ('Admin_15_LoTrinh_ChiTiet.png', AW, 'Hình 3.x. Web Admin – Chi tiết lộ trình và danh sách trạm'),
    ('Admin_17_DonHang_VNPAY.png', AW, 'Hình 3.x. Web Admin – Đơn hàng: đơn đã thanh toán qua VNPAY sandbox và đơn có giao dịch bị hủy (Chờ thanh toán)'),
])
insert_after_caption('Hình 3.17. ', [
    ('Word_Soat_CapNhat_TraCuu.png', 11.0, 'Hình 3.x. Ứng dụng soát vé – Cập nhật gói kiểm tra giữa phiên (trái) và tra cứu khẩn cấp theo CCCD/SĐT (phải)'),
    ('Word_Soat_XacNhan_TamKhoa.png', 11.0, 'Hình 3.x. Ứng dụng soát vé – Xác nhận lên xe thủ công (trái) và tạm khóa vé nghi vấn kèm lý do (phải)'),
])

# Danh so lai Hinh 3.x theo thu tu
caps = [p for p in P() if p.style.name == 'DanhMucHinh' and re.match(r'Hình 3\.(\d+|x)\. ', p.text)]
num = {}
for k, p in enumerate(caps, 1):
    m = re.match(r'Hình 3\.(\d+|x)\. ', p.text)
    num[p.text[m.end():]] = k
    r0 = p.runs[0]
    assert r0.text.startswith(m.group(0)), p.text
    r0.text = f'Hình 3.{k}. ' + r0.text[len(m.group(0)):]
log.append(f'danh so lai {len(caps)} hinh chuong 3')


def n(title_start):
    ks = [v for t, v in num.items() if t.startswith(title_start)]
    assert len(ks) == 1, title_start
    return ks[0]


def rep(old, new):
    ps = [p for p in P() if old in p.text and not p.style.name.lower().startswith('toc')]
    assert len(ps) == 1, (old, len(ps))
    p = ps[0]
    for r in p.runs:
        if old in r.text:
            r.text = r.text.replace(old, new)
            log.append('thay: ' + new[:80])
            return
    raise AssertionError('old spans runs: ' + old)


rep('qua đường hầm ngrok (TC-17, Bảng 3.2).',
    f'qua đường hầm ngrok (TC-17, Bảng 3.2; Hình 3.{n("Thanh toán qua VNPAY")} – Hình 3.{n("Trang kết quả (Return)")}).')
rep('chỉ mở khóa được vé đang TamKhoa và còn hạn.',
    f'chỉ mở khóa được vé đang TamKhoa và còn hạn (Hình 3.{n("Web Admin – Tài khoản")} – Hình 3.{n("Web Admin – Chi tiết lộ trình")}).')
rep('và 158 chuyến đang chạy', 'và 316 chuyến đang chạy (mỗi tuyến một chuyến cho mỗi chiều)')

d.save(DST)
print('\n'.join(log))
