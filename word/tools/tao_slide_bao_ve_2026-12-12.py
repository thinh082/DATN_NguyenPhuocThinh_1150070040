"""Tao slide bao ve DATN SmartBus (xanh duong - xam - trang, font Tahoma)."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DIAG = os.path.join(ROOT, 'word', 'diagrams')
SHOT = os.path.join(ROOT, 'word', 'screenshots')
LOGO = os.path.join(os.path.dirname(__file__), 'logo_hcmunre.png')
OUT = os.path.join(ROOT, 'word', 'NopBai_DATN_1150070040', 'NguyenPhuocThinh_1150070040_SlideBaoVe.pptx')

FONT = 'Tahoma'
NAVY = RGBColor(0x0B, 0x3D, 0x91)
BLUE = RGBColor(0x1E, 0x6F, 0xD9)
SKY = RGBColor(0xE8, 0xF1, 0xFC)
GRAY = RGBColor(0x5F, 0x6B, 0x7A)
DARK = RGBColor(0x1F, 0x29, 0x37)
LIGHT = RGBColor(0xF3, 0xF5, 0xF8)
LINE = RGBColor(0xD5, 0xDC, 0xE4)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

W, H = Inches(13.333), Inches(7.5)
TOTAL = 15

prs = Presentation()
prs.slide_width, prs.slide_height = W, H
BLANK = prs.slide_layouts[6]


def rect(slide, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE, lw=0.75):
    s = slide.shapes.add_shape(shape, x, y, w, h)
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = 0.06
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(lw)
    s.shadow.inherit = False
    return s


def set_bullet(p, char='•', color=BLUE, indent=0.22, level_left=0.0):
    pPr = p._p.get_or_add_pPr()
    pPr.set('marL', str(Inches(level_left + indent)))
    pPr.set('indent', str(-Inches(indent)))
    for tag in ('a:buClr', 'a:buFont', 'a:buChar', 'a:buNone'):
        for e in pPr.findall(qn(tag)):
            pPr.remove(e)
    clr = etree.SubElement(pPr, qn('a:buClr'))
    etree.SubElement(clr, qn('a:srgbClr')).set('val', str(color))
    etree.SubElement(pPr, qn('a:buFont')).set('typeface', FONT)
    etree.SubElement(pPr, qn('a:buChar')).set('char', char)


def run(p, text, size, color=DARK, bold=False, italic=False):
    r = p.add_run()
    r.text = text
    f = r.font
    f.name, f.size, f.bold, f.italic = FONT, Pt(size), bold, italic
    f.color.rgb = color
    rPr = r._r.get_or_add_rPr()
    for tag in ('a:ea', 'a:cs'):
        e = etree.SubElement(rPr, qn(tag))
        e.set('typeface', FONT)
    return r


def text(slide, x, y, w, h, items, size=16, color=DARK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         space=6, bullet=False, bold=False, line_spacing=1.1):
    """items: list of str | (str, opts). '**A**: B' -> A dam."""
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    if isinstance(items, str):
        items = [items]
    for i, it in enumerate(items):
        opts = {}
        if isinstance(it, tuple):
            it, opts = it
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = opts.get('align', align)
        p.space_after = Pt(opts.get('space', space))
        p.line_spacing = line_spacing
        sz = opts.get('size', size)
        col = opts.get('color', color)
        b = opts.get('bullet', bullet)
        if b:
            set_bullet(p, opts.get('char', '•'), opts.get('bcolor', BLUE), level_left=opts.get('left', 0.0))
        for k, seg in enumerate(it.split('**')):
            if seg:
                if k % 2:
                    run(p, seg, sz, opts.get('hcolor', NAVY), True)
                else:
                    run(p, seg, sz, col, opts.get('bold', bold), opts.get('italic', False))
    return tb


def picture(slide, path, x, y, w, h, border=True):
    iw, ih = Image.open(path).size
    scale = min(w / iw, h / ih)
    pw, ph = int(iw * scale), int(ih * scale)
    px, py = x + (w - pw) // 2, y + (h - ph) // 2
    pic = slide.shapes.add_picture(path, px, py, pw, ph)
    if border:
        pic.line.color.rgb = LINE
        pic.line.width = Pt(0.75)
    return pic


def header(slide, section, title, n):
    rect(slide, 0, 0, W, Inches(0.12), fill=NAVY)
    text(slide, Inches(0.6), Inches(0.3), Inches(10), Inches(0.35), section.upper(), size=12, color=BLUE, bold=True)
    text(slide, Inches(0.6), Inches(0.6), Inches(12.1), Inches(0.6), title, size=26, color=NAVY, bold=True)
    rect(slide, Inches(0.6), Inches(1.25), Inches(1.1), Inches(0.05), fill=BLUE)
    rect(slide, Inches(1.7), Inches(1.27), Inches(11.03), Inches(0.012), fill=LINE)
    # footer
    rect(slide, 0, H - Inches(0.42), W, Inches(0.42), fill=LIGHT)
    text(slide, Inches(0.6), H - Inches(0.38), Inches(10), Inches(0.32),
         'SmartBus  |  Đồ án tốt nghiệp – Nguyễn Phước Thịnh (1150070040)  |  HCMUNRE 2026',
         size=10, color=GRAY, anchor=MSO_ANCHOR.MIDDLE)
    text(slide, W - Inches(1.6), H - Inches(0.38), Inches(1.0), Inches(0.32), f'{n} / {TOTAL}',
         size=10, color=GRAY, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)


def card(slide, x, y, w, h, title=None, items=(), size=14, fill=WHITE, title_size=16, accent=True, space=5):
    rect(slide, x, y, w, h, fill=fill, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    top = y + Inches(0.15)
    if accent:
        rect(slide, x, y + Inches(0.18), Inches(0.07), Inches(0.42), fill=BLUE)
    if title:
        text(slide, x + Inches(0.22), top, w - Inches(0.4), Inches(0.5), title, size=title_size, color=NAVY, bold=True)
        top += Inches(0.5)
    if items:
        text(slide, x + Inches(0.22), top, w - Inches(0.4), y + h - top - Inches(0.1),
             [(i, {'bullet': True}) for i in items], size=size, space=space)


def stat(slide, x, y, w, h, big, small, fill=SKY):
    rect(slide, x, y, w, h, fill=fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text(slide, x, y + Inches(0.12), w, Inches(0.6), big, size=26, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    text(slide, x + Inches(0.1), y + Inches(0.72), w - Inches(0.2), h - Inches(0.8), small, size=12, color=GRAY,
         align=PP_ALIGN.CENTER)


def new(section=None, title=None):
    s = prs.slides.add_slide(BLANK)
    n = len(prs.slides)
    if title:
        header(s, section, title, n)
    return s


def arrow(slide, x1, y1, x2, y2, color=BLUE, label=None, lx=None, ly=None):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, int(x1), int(y1), int(x2), int(y2))
    c.line.color.rgb = color
    c.line.width = Pt(1.75)
    ln = c.line._get_or_add_ln()
    etree.SubElement(ln, qn('a:tailEnd')).set('type', 'triangle')
    if label:
        text(slide, lx, ly, Inches(2.6), Inches(0.3), label, size=11, color=GRAY, align=PP_ALIGN.CENTER)
    return c


def node(slide, x, y, w, h, title, sub=None, fill=WHITE, line=BLUE, tcolor=NAVY, size=14):
    rect(slide, x, y, w, h, fill=fill, line=line, shape=MSO_SHAPE.ROUNDED_RECTANGLE, lw=1.25)
    items = [(title, {'bold': True, 'color': tcolor, 'size': size, 'space': 2})]
    if sub:
        items.append((sub, {'size': 11, 'color': GRAY, 'space': 0}))
    text(slide, x + Inches(0.08), y, w - Inches(0.16), h, items, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


CX = Inches(0.6)          # le trai noi dung
CW = Inches(12.13)        # rong noi dung
CY = Inches(1.5)          # dinh noi dung
CH = Inches(5.45)         # cao noi dung

# 1. Bia ---------------------------------------------------------------------------------------
s = new()
rect(s, 0, 0, W, H, fill=WHITE)
rect(s, 0, 0, Inches(0.35), H, fill=NAVY)
rect(s, Inches(0.35), 0, Inches(0.08), H, fill=BLUE)
s.shapes.add_picture(LOGO, Inches(1.0), Inches(0.55), Inches(1.15), Inches(1.15))
text(s, Inches(2.35), Inches(0.68), Inches(10), Inches(0.9),
     [('TRƯỜNG ĐẠI HỌC TÀI NGUYÊN VÀ MÔI TRƯỜNG TP.HCM', {'bold': True, 'color': NAVY, 'size': 18, 'space': 4}),
      ('KHOA CÔNG NGHỆ THÔNG TIN   •   NGÀNH HỆ THỐNG THÔNG TIN', {'color': GRAY, 'size': 15})])
text(s, Inches(1.0), Inches(2.2), Inches(11.5), Inches(0.5), 'BÁO CÁO BẢO VỆ ĐỒ ÁN TỐT NGHIỆP', size=18, color=BLUE, bold=True)
text(s, Inches(1.0), Inches(2.7), Inches(11.6), Inches(1.6),
     'XÂY DỰNG HỆ THỐNG XÁC THỰC VÀ QUẢN LÝ LƯỢT ĐI XE BUÝT SỬ DỤNG MÃ QR ĐỘNG, '
     'CHỮ KÝ SỐ VÀ CƠ CHẾ XÁC THỰC NGOẠI TUYẾN', size=28, color=NAVY, bold=True, line_spacing=1.15)
rect(s, Inches(1.0), Inches(4.5), Inches(1.4), Inches(0.06), fill=BLUE)
text(s, Inches(1.0), Inches(4.8), Inches(7.5), Inches(1.6),
     ['**Sinh viên thực hiện:** Nguyễn Phước Thịnh',
      '**MSSV:** 1150070040   •   **Lớp:** 11_ĐH_TMĐT',
      '**Giảng viên hướng dẫn:** ThS. Từ Thanh Trí'], size=17, color=DARK, space=8)
text(s, Inches(1.0), Inches(6.65), Inches(8), Inches(0.4), 'TP. Hồ Chí Minh, tháng 12 năm 2026', size=14, color=GRAY)

# 2. Muc luc -----------------------------------------------------------------------------------
s = new('Nội dung trình bày', 'Nội dung trình bày', )
parts = [('01', 'Tóm tắt đồ án', ['Nghị quyết 09/2026/NQ-HĐND', 'Vấn đề phần mềm giải quyết', 'Cơ chế bảo mật']),
         ('02', 'Thiết kế hệ thống', ['Công nghệ sử dụng', 'Kiến trúc Client – Server', 'Thuật toán tiêu biểu', 'Một số sơ đồ']),
         ('03', 'Kết quả đạt được', ['Đã làm được', 'Chưa làm được', 'Định hướng phát triển'])]
cw = Inches(3.8)
for i, (num, ttl, subs) in enumerate(parts):
    x = CX + i * (cw + Inches(0.36))
    y = Inches(1.9)
    rect(s, x, y, cw, Inches(4.4), fill=WHITE, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(s, x, y, cw, Inches(1.35), fill=NAVY if i != 1 else BLUE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(s, x, y + Inches(1.0), cw, Inches(0.35), fill=NAVY if i != 1 else BLUE)
    text(s, x + Inches(0.3), y + Inches(0.15), Inches(1.2), Inches(0.7), num, size=32, color=WHITE, bold=True)
    text(s, x + Inches(1.35), y + Inches(0.33), cw - Inches(1.5), Inches(0.8), ttl, size=19, color=WHITE, bold=True)
    text(s, x + Inches(0.35), y + Inches(1.65), cw - Inches(0.6), Inches(2.6),
         [(t, {'bullet': True}) for t in subs], size=16, space=12)

# 3. Nghi quyet ---------------------------------------------------------------------------------
s = new('Phần 1 – Tóm tắt đồ án', 'Nghị quyết 09/2026/NQ-HĐND TP.HCM nói gì?')
card(s, CX, CY, Inches(7.7), Inches(4.0), 'Nội dung chính (HĐND TP.HCM ban hành 19/06/2026)', [
    'Hỗ trợ **100% giá vé xe buýt** cho người dân từ 01/07/2026 đến 31/12/2026.',
    'Áp dụng trên **134 tuyến** nội tỉnh: Điều 3 – 109 tuyến có trợ giá; Điều 4 – 25 tuyến không trợ giá.',
    '**Giai đoạn 1** (01/07 – 30/09/2026): miễn phí, chưa bắt buộc định danh hành khách.',
    '**Giai đoạn 2** (01/10 – 31/12/2026): bắt buộc xác thực điện tử hành khách; kinh phí được thanh, quyết toán '
    'theo sản lượng lượt đi thực tế (điểm d khoản 1 Điều 6).'], size=15, space=9)
gx = CX + Inches(7.95)
gw = Inches(4.18)
stat(s, gx, CY, gw, Inches(1.25), '100%', 'giá vé được hỗ trợ đến hết năm 2026')
stat(s, gx, CY + Inches(1.37), gw, Inches(1.25), '134 tuyến', '109 tuyến (Điều 3) + 25 tuyến (Điều 4)')
stat(s, gx, CY + Inches(2.74), gw, Inches(1.25), '2 giai đoạn', 'từ miễn phí tự do đến bắt buộc xác thực')
rect(s, CX, CY + Inches(4.2), CW, Inches(1.1), fill=SKY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, CX + Inches(0.3), CY + Inches(4.2), CW - Inches(0.6), Inches(1.1),
     '**Yêu cầu đặt ra: **cần có dữ liệu lượt đi được xác thực, khó làm giả, làm căn cứ để cơ quan quản lý đối soát '
     'và cấp kinh phí trợ giá cho đơn vị vận tải.', size=16, anchor=MSO_ANCHOR.MIDDLE)

# 4. Van de -> giai phap -----------------------------------------------------------------------
s = new('Phần 1 – Tóm tắt đồ án', 'Phần mềm SmartBus giải quyết vấn đề gì?')
rows = [('Vé QR tĩnh bị chụp ảnh, chia sẻ; nguy cơ khai khống lượt đi',
         'Mã QR động đổi mỗi 30 giây, vé có chữ ký số; mỗi lượt quét được ghi nhận và lưu nhật ký'),
        ('Xe buýt đi qua khu vực sóng yếu, soát vé trực tuyến bị gián đoạn',
         'Soát vé ngoại tuyến ngay trên máy, tự đồng bộ về máy chủ khi có mạng'),
        ('Nhiều máy soát vé cùng quét một vé khi mất mạng',
         'Máy chủ phát hiện quét trùng khi đồng bộ, chỉ công nhận một lượt và tạo cảnh báo gian lận'),
        ('134 tuyến miễn phí cùng tồn tại với 24 tuyến tính phí',
         'Định danh để cấp thẻ miễn phí; mua vé tuyến tính phí theo chặng, thanh toán qua VNPAY')]
lw_, rw_ = Inches(5.2), Inches(6.2)
text(s, CX, CY - Inches(0.05), lw_, Inches(0.4), 'Vấn đề', size=15, color=GRAY, bold=True)
text(s, CX + lw_ + Inches(0.73), CY - Inches(0.05), rw_, Inches(0.4), 'Giải pháp của SmartBus', size=15, color=GRAY, bold=True)
rh = Inches(0.8)
for i, (a, b) in enumerate(rows):
    y = CY + Inches(0.4) + i * (rh + Inches(0.14))
    rect(s, CX, y, lw_, rh, fill=LIGHT, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, CX + Inches(0.2), y, lw_ - Inches(0.3), rh, a, size=14, anchor=MSO_ANCHOR.MIDDLE)
    ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, CX + lw_ + Inches(0.15), y + Inches(0.25), Inches(0.45), Inches(0.3))
    ar.fill.solid(); ar.fill.fore_color.rgb = BLUE; ar.line.fill.background()
    rect(s, CX + lw_ + Inches(0.73), y, rw_, rh, fill=SKY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, CX + lw_ + Inches(0.93), y, rw_ - Inches(0.3), rh, b, size=14, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
py = CY + Inches(4.25)
text(s, CX, py, CW, Inches(0.35), 'Hệ thống gồm 3 phân hệ dùng chung một máy chủ:', size=14, color=GRAY, bold=True)
mods = [('Ứng dụng Hành khách', 'định danh, thẻ miễn phí, mua vé, QR động'),
        ('Ứng dụng Soát vé', 'quét QR kể cả khi mất mạng, đồng bộ'),
        ('Web Quản trị', 'tuyến, chính sách, nhật ký, cảnh báo, hoàn tiền')]
mw = Inches(3.9)
for i, (a, b) in enumerate(mods):
    node(s, CX + i * (mw + Inches(0.215)), py + Inches(0.4), mw, Inches(0.78), a, b, fill=WHITE, size=14)

# 5. Bao mat -----------------------------------------------------------------------------------
s = new('Phần 1 – Tóm tắt đồ án', 'Cơ chế bảo mật của phần mềm')
sec = [('Mã QR động 30 giây', ['Mã TOTP 8 số theo RFC 6238, đổi mỗi 30 giây', 'Mỗi vé có khóa riêng sinh bằng HKDF-SHA256',
                               'Chặn chụp màn hình; ảnh chụp cũ tự hết hiệu lực']),
       ('Chữ ký số ECDSA P-256', ['Máy chủ ký dữ liệu vé bằng khóa bí mật', 'Máy soát vé xác minh bằng khóa công khai, không cần mạng',
                                  'Không thể tự tạo hoặc sửa vé']),
       ('Soát vé ngoại tuyến an toàn', ['Gói kiểm tra lưu trong kho mã hóa SQLCipher', 'Kiểm tra 5 lớp ngay trên máy',
                                        'Mỗi vé chỉ được công nhận 1 lượt/chuyến']),
       ('Bảo vệ dữ liệu cá nhân', ['Số CCCD mã hóa AES-256-GCM', 'Tra cứu bằng giá trị băm, không lưu bản rõ',
                                   'CCCD, số điện thoại hiển thị dạng che số']),
       ('Xác thực và phân quyền', ['Đăng nhập bằng JWT', '3 vai trò: Hành khách, Nhân viên soát vé, Quản trị viên',
                                   'Quản lý, khóa thiết bị soát vé']),
       ('Thanh toán an toàn (VNPAY)', ['Tham số thanh toán ký HMAC-SHA512', 'Đơn chỉ được xác nhận khi máy chủ nhận IPN hợp lệ',
                                       'Chống xử lý trùng một giao dịch'])]
cw, ch = Inches(3.93), Inches(2.6)
for i, (t, its) in enumerate(sec):
    x = CX + (i % 3) * (cw + Inches(0.17))
    y = CY + (i // 3) * (ch + Inches(0.2))
    card(s, x, y, cw, ch, t, its, size=14, title_size=16, space=8)

# 6. Cong nghe ---------------------------------------------------------------------------------
s = new('Phần 2 – Thiết kế hệ thống', 'Công nghệ sử dụng')
tech = [('Máy chủ (Backend)', ['ASP.NET Core 8 Web API', 'Entity Framework Core', 'SQL Server – CSDL 34 bảng',
                               'Redis (tùy chọn), Cloudinary lưu minh chứng']),
        ('Ứng dụng di động', ['React Native + Expo SDK 58', 'TypeScript', 'SQLCipher – kho dữ liệu ngoại tuyến mã hóa',
                              'Camera quét QR, SecureStore']),
        ('Web quản trị', ['React 19 + TypeScript', 'Vite', 'Giao diện quản lý tuyến, chuyến, vé, hoàn tiền, báo cáo']),
        ('Bảo mật và tích hợp', ['ECDSA P-256, HKDF-SHA256', 'TOTP RFC 6238, AES-256-GCM', 'JWT',
                                 'VNPAY sandbox (HMAC-SHA512)'])]
cw = Inches(2.9)
for i, (t, its) in enumerate(tech):
    x = CX + i * (cw + Inches(0.177))
    rect(s, x, CY, cw, Inches(5.3), fill=WHITE, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(s, x, CY, cw, Inches(0.85), fill=NAVY if i % 2 == 0 else BLUE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(s, x, CY + Inches(0.6), cw, Inches(0.25), fill=NAVY if i % 2 == 0 else BLUE)
    text(s, x + Inches(0.1), CY, cw - Inches(0.2), Inches(0.85), t, size=16, color=WHITE, bold=True,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + Inches(0.25), CY + Inches(1.1), cw - Inches(0.45), Inches(4.0),
         [(v, {'bullet': True}) for v in its], size=16, space=14)

# 7. Kien truc Client - Server -------------------------------------------------------------------
s = new('Phần 2 – Thiết kế hệ thống', 'Kiến trúc Client – Server')
text(s, CX, CY - Inches(0.05), Inches(3), Inches(0.35), 'CLIENT', size=13, color=BLUE, bold=True)
bw, bh = Inches(3.0), Inches(0.95)
xs = [CX + Inches(0.35), CX + Inches(4.55), CX + Inches(8.75)]
yc = CY + Inches(0.35)
node(s, xs[0], yc, bw, bh, 'Ứng dụng Hành khách', 'React Native – hiện QR động')
node(s, xs[1], yc, bw, bh, 'Ứng dụng Soát vé', 'React Native – kho SQLCipher ngoại tuyến')
node(s, xs[2], yc, bw, bh, 'Web Quản trị', 'React + Vite')
arrow(s, xs[1], yc + bh // 2, xs[0] + bw, yc + bh // 2, color=GRAY)
text(s, xs[0] + bw, yc - Inches(0.05), xs[1] - xs[0] - bw, Inches(0.3), 'quét QR động', size=11, color=GRAY,
     align=PP_ALIGN.CENTER)
sy = CY + Inches(2.25)
sx, sw, sh = CX + Inches(3.3), Inches(5.5), Inches(1.3)
for x in xs:
    arrow(s, x + bw // 2, yc + bh, sx + sw // 2 + (x - xs[1]) * 0.45, sy)
text(s, CX + Inches(7.0), CY + Inches(1.45), Inches(3.5), Inches(0.35), 'HTTP/REST (JSON) + JWT', size=12, color=GRAY)
text(s, CX, sy - Inches(0.05), Inches(3), Inches(0.35), 'SERVER', size=13, color=BLUE, bold=True)
rect(s, sx, sy, sw, sh, fill=NAVY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, sx, sy + Inches(0.12), sw, Inches(0.45), 'SmartBus API – ASP.NET Core 8', size=17, color=WHITE, bold=True,
     align=PP_ALIGN.CENTER)
text(s, sx, sy + Inches(0.6), sw, Inches(0.6), 'Controller  →  Service (nghiệp vụ, mật mã)  →  EF Core', size=13,
     color=SKY, align=PP_ALIGN.CENTER)
dy = CY + Inches(4.25)
dw, dh = Inches(2.65), Inches(0.9)
deps = [('SQL Server', 'SmartBusDb – 34 bảng'), ('Redis', 'bộ nhớ đệm (tùy chọn)'),
        ('Cloudinary', 'lưu ảnh minh chứng'), ('Cổng VNPAY', 'sandbox – thanh toán, IPN')]
for i, (a, b) in enumerate(deps):
    x = CX + Inches(0.35) + i * (dw + Inches(0.33))
    node(s, x, dy, dw, dh, a, b, fill=LIGHT, line=GRAY, tcolor=DARK, size=14)
    arrow(s, sx + sw // 2 + (x + dw // 2 - (sx + sw // 2)) * 0.6, sy + sh, x + dw // 2, dy, color=GRAY)

# 8. Thuat toan 1 ------------------------------------------------------------------------------
s = new('Phần 2 – Thiết kế hệ thống', 'Thuật toán tiêu biểu: phát hành vé, QR động và soát vé 5 lớp')
picture(s, os.path.join(DIAG, 'SoDoThuatToan_TongQuan_QR_va_SoatVe.png'), CX, CY, Inches(8.6), Inches(5.0))
card(s, CX + Inches(8.8), CY, Inches(3.33), Inches(5.0), 'Ba giai đoạn', [
    '**Máy chủ:** ký số dữ liệu vé (ECDSA), sinh khóa TOTP riêng (HKDF), mã hóa AES-256-GCM.',
    '**Ứng dụng hành khách:** mỗi 30 giây tính mã TOTP 8 số, ghép với chữ ký thành QR động.',
    '**Ứng dụng soát vé:** kiểm tra 5 lớp ngoại tuyến, lưu nhật ký và đồng bộ khi có mạng.'], size=13, space=10)
text(s, CX, CY + Inches(5.05), Inches(8.6), Inches(0.35), 'Sơ đồ thuật toán tổng quan mã QR động và soát vé',
     size=11, color=GRAY, align=PP_ALIGN.CENTER)

# 9. Thuat toan 2 ------------------------------------------------------------------------------
s = new('Phần 2 – Thiết kế hệ thống', 'Thuật toán tiêu biểu: kiểm tra 5 lớp và đồng bộ chống quét trùng')
picture(s, os.path.join(DIAG, 'LuuDo_03_DongBoQuetTrung.png'), CX, CY, Inches(4.3), Inches(5.3))
card(s, CX + Inches(4.55), CY, Inches(7.58), Inches(2.75), '5 lớp kiểm tra tại máy soát vé (không cần mạng)', [
    '**Lớp 1 –** Định dạng mã QR',
    '**Lớp 2 –** Phạm vi tuyến (thẻ miễn phí không dùng cho tuyến tính phí)',
    '**Lớp 3 –** Chữ ký số ECDSA P-256',
    '**Lớp 4 –** Mã TOTP (lệch tối đa ±30 giây)',
    '**Lớp 5 –** Chống quét trùng: mỗi vé 1 lượt/chuyến, quét lại báo “Vé đã sử dụng”'], size=14, space=4)
card(s, CX + Inches(4.55), CY + Inches(2.9), Inches(7.58), Inches(2.4), 'Đồng bộ và phát hiện quét trùng tại máy chủ', [
    'Máy soát vé gửi lượt quét ngay khi có mạng, hoặc gửi bù khi có mạng trở lại.',
    'Mỗi lượt quét có mã riêng: gửi lại nhiều lần chỉ ghi nhận một lần.',
    'Máy chủ kiểm tra lại chữ ký, TOTP; nếu 2 máy cùng nhận một vé thì công nhận lượt đầu, '
    'từ chối lượt sau (QUET_TRUNG) và tạo cảnh báo gian lận.'], size=14, space=5)

# 10. Use Case --------------------------------------------------------------------------------
s = new('Phần 2 – Thiết kế hệ thống', 'Sơ đồ Use Case tổng quát')
picture(s, os.path.join(DIAG, 'Hinh_2_01_UseCase_TongQuat.png'), CX, CY, Inches(6.9), Inches(5.35))
card(s, CX + Inches(7.15), CY, Inches(4.98), Inches(5.35), 'Tác nhân và chức năng chính', [
    '**Hành khách:** đăng ký, định danh, nhận thẻ miễn phí, mua vé, thanh toán VNPAY, hiện QR động, hủy vé, xem lịch sử.',
    '**Nhân viên soát vé:** tải gói kiểm tra, quét QR ngoại tuyến, đồng bộ, tra cứu khẩn cấp.',
    '**Quản trị viên:** quản lý tuyến, chuyến, giá vé, hồ sơ ưu tiên, nhật ký, cảnh báo, hoàn tiền, thiết bị.',
    '**Cổng VNPAY:** xử lý thanh toán và gửi kết quả (IPN) về hệ thống.'], size=13, space=9)

# 11. Sequence VNPAY --------------------------------------------------------------------------
s = new('Phần 2 – Thiết kế hệ thống', 'Sơ đồ tuần tự: thanh toán qua VNPAY')
picture(s, os.path.join(DIAG, 'Hinh_Seq_ThanhToan_VNPAY.png'), CX, CY, Inches(6.9), Inches(5.35))
card(s, CX + Inches(7.15), CY, Inches(4.98), Inches(5.35), 'Luồng xử lý', [
    'Hành khách chọn vé tuyến tính phí; máy chủ tạo đơn và giao dịch, trả về đường dẫn thanh toán đã ký.',
    'Hành khách thanh toán trên trang VNPAY (môi trường sandbox).',
    'VNPAY gửi IPN: máy chủ kiểm tra chữ ký, số tiền, trạng thái.',
    'Thành công: đơn chuyển “Đã thanh toán” và phát hành vé. Thất bại: đơn giữ “Chờ thanh toán”.',
    'IPN gửi lại không phát hành thêm vé.'], size=13, space=8)

# 12. ERD -------------------------------------------------------------------------------------
s = new('Phần 2 – Thiết kế hệ thống', 'Thiết kế cơ sở dữ liệu: 34 bảng, chia 4 nhóm')
erds = [('Hinh_ERD_1_NguoiDung_DinhDanh.png', 'Người dùng và định danh'),
        ('Hinh_ERD_2_DonHang_ThanhToan_Ve.png', 'Đơn hàng, thanh toán và vé'),
        ('Hinh_ERD_3_MangLuoi_GiaVung.png', 'Mạng lưới tuyến và giá vùng'),
        ('Hinh_ERD_4_SoatVe_DongBo.png', 'Soát vé và đồng bộ')]
ew = Inches(2.9)
for i, (f, cap) in enumerate(erds):
    x = CX + i * (ew + Inches(0.177))
    rect(s, x, CY, ew, Inches(5.3), fill=WHITE, line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    picture(s, os.path.join(DIAG, f), x + Inches(0.1), CY + Inches(0.12), ew - Inches(0.2), Inches(4.45), border=False)
    rect(s, x, CY + Inches(4.65), ew, Inches(0.65), fill=SKY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, x, CY + Inches(4.65), ew, Inches(0.65), cap, size=13, color=NAVY, bold=True, align=PP_ALIGN.CENTER,
         anchor=MSO_ANCHOR.MIDDLE)

# 13. Da lam duoc -----------------------------------------------------------------------------
s = new('Phần 3 – Kết quả đạt được', 'Đã làm được')
card(s, CX, CY, Inches(7.3), Inches(3.95), None, [
    'Hoàn thiện **3 phân hệ**: ứng dụng hành khách, ứng dụng soát vé, Web quản trị, dùng chung một máy chủ API.',
    'Định danh và cấp thẻ miễn phí 134 tuyến; mua vé 24 tuyến tính phí theo chặng; **thanh toán VNPAY sandbox**; hủy vé – hoàn tiền.',
    'Phát hành vé ký số, **QR động 30 giây**; soát vé **ngoại tuyến 5 lớp**; đồng bộ phát hiện quét trùng, cảnh báo gian lận.',
    'Web quản trị: tuyến, lộ trình, chuyến, biểu giá, hồ sơ ưu tiên, nhật ký soát vé, thiết bị, hoàn tiền, báo cáo.',
    'Thử nghiệm trên điện thoại Android Nubia A36: soát vé khi mất mạng, chặn quét lại, đồng bộ khi có mạng.'],
     size=15, accent=False, space=10)
sw_ = Inches(2.3)
for i, (big, small) in enumerate([('3', 'phân hệ hoàn chỉnh'), ('158', 'tuyến xe buýt TP.HCM'), ('224/224', 'ca kiểm thử tự động đạt')]):
    stat(s, CX + i * (sw_ + Inches(0.2)), CY + Inches(4.1), sw_, Inches(1.25), big, small)
shots = ['App_03_Vi134MienPhi.png', 'App_15_ThanhToan_VNPAY.png', 'Soat_02_KetQua_HopLe.png']
caps = ['Thẻ miễn phí – QR động', 'Thanh toán VNPAY', 'Soát vé hợp lệ']
pw = Inches(1.5)
for i, (f, cap) in enumerate(zip(shots, caps)):
    x = CX + Inches(7.55) + i * (pw + Inches(0.07))
    pic = picture(s, os.path.join(SHOT, f), x, CY + Inches(0.3), pw, Inches(4.4))
    text(s, x - Inches(0.05), pic.top + pic.height + Inches(0.08), pw + Inches(0.1), Inches(0.5), cap, size=11, color=GRAY,
         align=PP_ALIGN.CENTER)

# 14. Chua lam duoc + dinh huong ---------------------------------------------------------------
s = new('Phần 3 – Kết quả đạt được', 'Chưa làm được và định hướng phát triển')
card(s, CX, CY, Inches(5.95), Inches(5.3), 'Chưa làm được', [
    'Xác thực VNeID, thẻ ngân hàng, ví điện tử đang ở mức mô phỏng.',
    'VNPAY mới chạy môi trường sandbox, chưa đối soát giao dịch tài chính; hoàn tiền còn chuyển khoản thủ công.',
    'Ranh giới vùng giá chia đều theo mốc lộ trình do chưa có dữ liệu chặng chính thức.',
    'Chưa có báo cáo lượt đi theo Điều 3, Điều 4 phục vụ quyết toán.',
    'Chưa đo thời gian xác thực (p95) trên thiết bị thật; chưa thử hai điện thoại thật cùng quét khi mất mạng.',
    'Tra cứu khẩn cấp chưa ghi nhật ký riêng từng lần.'], size=15, space=10)
card(s, CX + Inches(6.18), CY, Inches(5.95), Inches(5.3), 'Định hướng phát triển', [
    'Chuyển VNPAY sang môi trường thật; đối soát giao dịch và API hoàn tiền tự động.',
    'Kết nối định danh điện tử VNeID mức độ 2, đọc CCCD gắn chip NFC trên thiết bị soát vé.',
    'Tự động tạm khóa vé vi phạm khi phát hiện gian lận; bổ sung báo cáo phục vụ quyết toán.',
    'Đo kiểm chịu tải quy mô lớn, triển khai trên hạ tầng đám mây có cân bằng tải.',
    'Cập nhật thời hạn chính sách, thẻ miễn phí và danh sách tuyến nếu TP.HCM gia hạn chính sách sang năm 2027.'],
     size=15, space=10, fill=SKY)

# 15. Cam on ----------------------------------------------------------------------------------
s = new()
rect(s, 0, 0, W, H, fill=NAVY)
rect(s, 0, H - Inches(0.25), W, Inches(0.25), fill=BLUE)
s.shapes.add_picture(LOGO, (W - Inches(1.3)) // 2, Inches(1.3), Inches(1.3), Inches(1.3))
text(s, 0, Inches(3.0), W, Inches(1.0), 'CẢM ƠN QUÝ THẦY CÔ ĐÃ LẮNG NGHE', size=36, color=WHITE, bold=True,
     align=PP_ALIGN.CENTER)
rect(s, (W - Inches(1.4)) // 2, Inches(4.1), Inches(1.4), Inches(0.06), fill=WHITE)
text(s, 0, Inches(4.4), W, Inches(0.6), 'Kính mong nhận được ý kiến đóng góp của Hội đồng', size=18, color=SKY,
     align=PP_ALIGN.CENTER)
text(s, 0, Inches(5.6), W, Inches(0.5), 'Nguyễn Phước Thịnh – MSSV 1150070040 – Lớp 11_ĐH_TMĐT', size=14,
     color=SKY, align=PP_ALIGN.CENTER)

assert len(prs.slides) == TOTAL, len(prs.slides)
prs.save(OUT)
print('Saved', OUT)
