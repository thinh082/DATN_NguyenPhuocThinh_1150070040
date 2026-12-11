"""Cap nhat Use Case, Activity/Sequence mua ve cho VNPAY va ve 2 trang moi cho UC Thanh toan VNPAY."""
import os, re
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'SmartBus - So do UML va ERD.drawio')
FONT = 'fontFamily=Times New Roman;fontSize=17.3;fontColor=#000000;'
tree = ET.parse(F)
root = tree.getroot()
D = {d.get('id'): d for d in root.findall('diagram')}


def cell(did, cid):
    return next(c for c in D[did].iter('mxCell') if c.get('id') == cid)


def geo(c, **kw):
    g = c.find('mxGeometry')
    for k, v in kw.items():
        g.set(k, str(v))


def q(v):
    return escape(v, {'"': '&quot;'})


# ---------- Use Case tong quat ----------
cell('tab1', 'uc_buy').set('value', 'Đặt vé &amp; Thanh toán'.replace('&amp;', '&'))
uc_root = D['tab1'].find('.//root')
for cid in ('uc_vnpay', 'a_vnpay', 'e_vnpay_ext', 'e_vnpay_act'):
    for c in list(uc_root):
        if c.get('id') == cid:
            uc_root.remove(c)
uc_xml = f'''<root>
<mxCell id="uc_vnpay" value="Thanh toán qua VNPAY" style="ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#000000;{FONT}" vertex="1" parent="1"><mxGeometry x="250" y="985" width="265" height="60" as="geometry" /></mxCell>
<mxCell id="a_vnpay" value="Cổng thanh toán&lt;br&gt;VNPAY" style="shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;fillColor=#FFFFFF;strokeColor=#000000;{FONT}fontStyle=1;" vertex="1" parent="1"><mxGeometry x="70" y="975" width="40" height="80" as="geometry" /></mxCell>
<mxCell id="e_vnpay_act" value="" style="endArrow=none;html=1;strokeColor=#000000;{FONT}labelBackgroundColor=#FFFFFF;" edge="1" parent="1" source="a_vnpay" target="uc_vnpay"><mxGeometry relative="1" as="geometry" /></mxCell>
<mxCell id="e_vnpay_ext" value="«extend»" style="endArrow=open;endSize=10;dashed=1;html=1;strokeColor=#000000;{FONT}labelBackgroundColor=#FFFFFF;edgeStyle=none;exitX=1;exitY=0.5;exitDx=0;exitDy=0;" edge="1" parent="1" source="uc_vnpay" target="uc_buy"><mxGeometry relative="1" as="geometry"><Array as="points"><mxPoint x="600" y="1015" /><mxPoint x="600" y="605" /><mxPoint x="722" y="605" /></Array></mxGeometry></mxCell>
</root>'''
for c in ET.fromstring(uc_xml):
    uc_root.append(c)

# ---------- Activity mua ve (tab4) ----------
c = cell('tab4', 'a3_pay')
c.set('value', 'Chọn thanh toán qua VNPAY (Sơ đồ thanh toán VNPAY) hoặc thanh toán mô phỏng')
geo(c, y=398, height=80)
cell('tab4', 'a3_d1').set('value', 'Thanh toán thành công?')
geo(cell('tab4', 'a3_d1'), x=147.5, width=185, y=503, height=68)
c = cell('tab4', 'a3_fail')
c.set('value', 'Ghi giao dịch thất bại, không phát hành vé')
geo(c, x=455, y=497, height=80, width=170)
for pt in cell('tab4', 'e3_5').iter('mxPoint'):
    pt.set('x', '815')
for eid, gx in (('e3_5', '0.5'), ('e3_8', '-0.55')):
    g = cell('tab4', eid).find('mxGeometry')
    g.set('x', gx)
    if eid == 'e3_8':
        g.set('y', '-12')

# ---------- Sequence mua ve (tab14) ----------
cell('tab14', 'm9_5').set('value', 'Hiển thị màn hình thanh toán')
cell('tab14', 'm9_6').set('value', 'Thanh toán (VNPAY / mô phỏng)')
cell('tab14', 'f9_g1').set('value', '[Thanh toán thành công]')
geo(cell('tab14', 'f9_g1'), width=220)
cell('tab14', 'f9_g2').set('value', '[Thất bại / Hủy giao dịch]')
geo(cell('tab14', 'f9_g2'), width=230)


# ---------- Trang moi: Activity thanh toan VNPAY ----------
def act_page():
    C = []
    BOX = f'rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#000000;{FONT}'
    DEC = f'rhombus;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#000000;{FONT}'
    LANE = f'swimlane;whiteSpace=wrap;html=1;startSize=32;fillColor=#FFFFFF;strokeColor=#000000;{FONT}fontStyle=1;'
    EDGE = f'edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;endArrow=classic;strokeColor=#000000;{FONT}labelBackgroundColor=#FFFFFF;'
    H = 1170
    C.append(f'<mxCell id="v_l1" value="Hành khách / Mobile App" style="{LANE}" vertex="1" parent="1"><mxGeometry x="20" y="20" width="330" height="{H}" as="geometry" /></mxCell>')
    C.append(f'<mxCell id="v_l2" value="Server SmartBus" style="{LANE}" vertex="1" parent="1"><mxGeometry x="350" y="20" width="440" height="{H}" as="geometry" /></mxCell>')
    C.append(f'<mxCell id="v_l3" value="Cổng thanh toán VNPAY" style="{LANE}" vertex="1" parent="1"><mxGeometry x="790" y="20" width="320" height="{H}" as="geometry" /></mxCell>')
    nodes = [
        ('st', '', 'ellipse;html=1;shape=startState;fillColor=#000000;strokeColor=#000000;', 170, 60, 30, 30),
        ('a1', 'Chọn Thanh toán qua VNPAY cho đơn chờ thanh toán', BOX, 70, 110, 230, 72),
        ('s1', 'Kiểm tra chủ đơn, trạng thái ChoThanhToan, hạn đơn và số tiền &gt; 0', BOX, 420, 110, 300, 72),
        ('d1', 'Đơn hợp lệ?', DEC, 487, 215, 165, 62),
        ('e1', 'Hiển thị thông báo lỗi', BOX, 70, 222, 230, 48),
        ('s2', 'Tạo ThanhToan (KhoiTao), ký tham số bằng HMAC-SHA512, trả URL thanh toán (hạn ≤ 15 phút)', BOX, 420, 310, 300, 96),
        ('a2', 'Mở trang VNPAY trên trình duyệt, thanh toán bằng thẻ hoặc hủy giao dịch', BOX, 70, 440, 230, 96),
        ('v1', 'Xử lý giao dịch và gọi IPN về máy chủ (GET /api/ThanhToan/vnpay-ipn)', BOX, 820, 440, 260, 96),
        ('s3', 'Kiểm tra chữ ký, mã giao dịch, số tiền và IPN đã xử lý hay chưa', BOX, 420, 570, 300, 72),
        ('d2', 'IPN hợp lệ?', DEC, 487, 675, 165, 62),
        ('v2', 'Nhận mã 97 / 01 / 04 / 02, máy chủ không cập nhật đơn', BOX, 820, 675, 260, 72),
        ('d3', 'Mã phản hồi 00?', DEC, 480, 775, 180, 62),
        ('s4', 'ThanhCong, DaThanhToan, phát hành vé', BOX, 375, 875, 200, 96),
        ('s5', 'ThatBai, đơn giữ ChoThanhToan', BOX, 590, 875, 185, 96),
        ('s6', 'Trả RspCode 00 cho VNPAY', BOX, 445, 1005, 250, 48),
        ('v3', 'Chuyển hành khách về trang Return', BOX, 820, 1005, 260, 48),
        ('a3', 'Quay lại ứng dụng; ứng dụng hỏi trạng thái mỗi 3 giây và hiển thị kết quả', BOX, 70, 1005, 230, 96),
        ('en', '', 'ellipse;html=1;shape=endState;fillColor=#000000;strokeColor=#000000;', 170, 1140, 30, 30),
    ]
    for nid, v, st, x, y, w, h in nodes:
        C.append(f'<mxCell id="v_{nid}" value="{v}" style="{st}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" /></mxCell>')
    edges = [
        ('st', 'a1', '', '', []), ('a1', 's1', '', 'exitX=1;exitY=0.5;entryX=0;entryY=0.5;', []),
        ('s1', 'd1', '', '', []), ('d1', 'e1', 'Không', 'exitX=0;exitY=0.5;entryX=1;entryY=0.5;', []),
        ('d1', 's2', 'Có', '', []),
        ('e1', 'en', '', 'exitX=0;exitY=0.5;entryX=0;entryY=0.5;', [(45, 246), (45, 1155)]),
        ('s2', 'a2', 'URL đã ký', 'exitX=0;exitY=0.5;entryX=0.5;entryY=0;', [(185, 358)]),
        ('a2', 'v1', 'Thanh toán / hủy', 'exitX=1;exitY=0.5;entryX=0;entryY=0.5;', []),
        ('v1', 's3', 'IPN', 'exitX=0.5;exitY=1;entryX=1;entryY=0.5;', [(950, 606)]),
        ('s3', 'd2', '', '', []), ('d2', 'v2', 'Không', 'exitX=1;exitY=0.5;entryX=0;entryY=0.5;', []),
        ('d2', 'd3', 'Có', '', []),
        ('d3', 's4', 'Có', 'exitX=0;exitY=0.5;entryX=0.5;entryY=0;', [(475, 806)]),
        ('d3', 's5', 'Không', 'exitX=1;exitY=0.5;entryX=0.5;entryY=0;', [(682, 806)]),
        ('s4', 's6', '', 'exitX=0.5;exitY=1;entryX=0.25;entryY=0;', []),
        ('s5', 's6', '', 'exitX=0.5;exitY=1;entryX=0.75;entryY=0;', []),
        ('s6', 'v3', '', 'exitX=1;exitY=0.5;entryX=0;entryY=0.5;', []),
        ('v2', 'v3', '', '', []),
        ('v3', 'a3', 'Return', 'exitX=0.5;exitY=1;entryX=1;entryY=0.75;', [(950, 1077)]),
        ('a3', 'en', '', '', []),
    ]
    for i, (a, b, lab, extra, points) in enumerate(edges):
        arr = ''.join(f'<mxPoint x="{x}" y="{y}" />' for x, y in points)
        g = f'<mxGeometry relative="1" as="geometry">{"<Array as=" + chr(34) + "points" + chr(34) + ">" + arr + "</Array>" if points else ""}</mxGeometry>'
        C.append(f'<mxCell id="v_x{i}" value="{lab}" style="{EDGE}{extra}" edge="1" parent="1" source="v_{a}" target="v_{b}">{g}</mxCell>')
    return C


# ---------- Trang moi: Sequence thanh toan VNPAY ----------
def seq_page():
    C = []
    LL = 'shape=umlLifeline;perimeter=lifelinePerimeter;whiteSpace=wrap;html=1;container=1;dropTarget=0;collapsible=0;recursiveResize=0;verticalAlign=top;outlineConnect=0;fillColor=#FFFFFF;strokeColor=#000000;' + FONT
    H = 1060
    parts = [('hk', 'Hành khách', 'participant=umlActor;spacingTop=36;whiteSpace=nowrap;', 60, 30), ('app', 'Mobile App', 'participant=umlBoundary;spacingTop=14;', 230, 146),
             ('sv', 'Server', 'participant=umlControl;spacingTop=14;', 520, 72), ('db', 'SQL Server', 'participant=umlEntity;spacingTop=14;', 820, 108),
             ('vn', 'Cổng VNPAY', 'participant=umlBoundary;spacingTop=14;', 1060, 146)]
    cx = {}
    for pid, name, extra, x, w in parts:
        C.append(f'<mxCell id="q_{pid}" value="{name}" style="{LL}{extra}" vertex="1" parent="1"><mxGeometry x="{x}" y="20" width="{w}" height="{H}" as="geometry" /></mxCell>')
        cx[pid] = x + w / 2
    bars = [('hk', 95, 900), ('app', 95, 900), ('sv', 150, 800), ('db', 185, 60), ('db', 595, 150), ('vn', 335, 520)]
    for i, (pid, y, h) in enumerate(bars):
        px = dict((p[0], p[3]) for p in parts)[pid]
        C.append(f'<mxCell id="q_b{i}" value="" style="html=1;points=[];perimeter=orthogonalPerimeter;fillColor=#FFFFFF;strokeColor=#000000;" vertex="1" parent="1"><mxGeometry x="{cx[pid] - 5}" y="{y}" width="10" height="{h}" as="geometry" /></mxCell>')
    SYNC = f'html=1;verticalAlign=bottom;endArrow=block;rounded=0;strokeColor=#000000;{FONT}labelBackgroundColor=#FFFFFF;'
    RET = f'html=1;verticalAlign=bottom;endArrow=open;dashed=1;endSize=8;rounded=0;strokeColor=#000000;{FONT}labelBackgroundColor=#FFFFFF;'
    SELF = f'html=1;align=left;verticalAlign=middle;labelPosition=right;verticalLabelPosition=middle;spacingLeft=8;endArrow=block;rounded=0;strokeColor=#000000;{FONT}labelBackgroundColor=#FFFFFF;'
    msgs = [
        ('hk', 'app', 'Chọn Thanh toán qua VNPAY', 130, SYNC),
        ('app', 'sv', 'POST /api/ThanhToan/vnpay/tao-url', 175, SYNC),
        ('sv', 'db', 'Kiểm tra đơn, tạo ThanhToan KhoiTao', 210, SYNC),
        ('db', 'sv', 'Đã lưu', 240, RET),
        ('sv', 'sv', 'Ký tham số HMAC-SHA512', 270, SELF),
        ('sv', 'app', 'URL thanh toán đã ký', 320, RET),
        ('app', 'vn', 'Mở URL trên trình duyệt', 355, SYNC),
        ('hk', 'vn', 'Nhập thẻ NCB, OTP hoặc hủy giao dịch', 410, SYNC),
        ('vn', 'sv', 'GET /api/ThanhToan/vnpay-ipn (tham số + vnp_SecureHash)', 470, SYNC),
        ('sv', 'sv', 'Kiểm tra chữ ký, số tiền, chống xử lý trùng', 505, SELF),
        ('sv', 'db', 'ThanhCong, DaThanhToan, phát hành vé', 625, SYNC),
        ('sv', 'db', 'ThatBai, đơn giữ ChoThanhToan', 705, SYNC),
        ('sv', 'vn', '{RspCode: 00} hoặc 97 / 04 / 01 / 02', 775, RET),
        ('vn', 'hk', 'Chuyển về trang Return (kết quả thanh toán)', 820, RET),
        ('app', 'sv', 'GET /api/ThanhToan/trang-thai', 905, SYNC),
        ('sv', 'app', 'trangThaiDonHang', 940, RET),
        ('app', 'hk', 'Báo thanh toán thành công, mở ví vé', 990, RET),
    ]
    for i, (a, b, lab, y, st) in enumerate(msgs):
        if a == b:
            x = cx[a] + 5
            pts = f'<Array as="points"><mxPoint x="{x + 45}" y="{y}" /><mxPoint x="{x + 45}" y="{y + 26}" /></Array>'
            C.append(f'<mxCell id="q_m{i}" value="{q(lab)}" style="{st}" edge="1" parent="1"><mxGeometry relative="1" as="geometry"><mxPoint x="{x}" y="{y}" as="sourcePoint" /><mxPoint x="{x}" y="{y + 26}" as="targetPoint" />{pts}</mxGeometry></mxCell>')
            continue
        dx = 5 if cx[b] > cx[a] else -5
        C.append(f'<mxCell id="q_m{i}" value="{q(lab)}" style="{st}" edge="1" parent="1"><mxGeometry relative="1" as="geometry"><mxPoint x="{cx[a] + dx}" y="{y}" as="sourcePoint" /><mxPoint x="{cx[b] - dx}" y="{y}" as="targetPoint" /></mxGeometry></mxCell>')
    FR = f'shape=umlFrame;whiteSpace=wrap;html=1;width=55;height=22;boundedLbl=1;verticalAlign=top;align=left;spacingLeft=6;fillColor=none;strokeColor=#000000;{FONT}fontStyle=1;'
    TXT = f'text;html=1;align=left;verticalAlign=middle;whiteSpace=nowrap;fillColor=#FFFFFF;strokeColor=none;{FONT}fontStyle=1;'
    C.append(f'<mxCell id="q_alt" value="alt" style="{FR}" vertex="1" parent="1"><mxGeometry x="500" y="555" width="460" height="175" as="geometry" /></mxCell>')
    C.append(f'<mxCell id="q_g1" value="[vnp_ResponseCode = 00]" style="{TXT}" vertex="1" parent="1"><mxGeometry x="565" y="559" width="230" height="20" as="geometry" /></mxCell>')
    C.append(f'<mxCell id="q_div" value="" style="endArrow=none;dashed=1;html=1;strokeColor=#000000;" edge="1" parent="1"><mxGeometry relative="1" as="geometry"><mxPoint x="500" y="650" as="sourcePoint" /><mxPoint x="960" y="650" as="targetPoint" /></mxGeometry></mxCell>')
    C.append(f'<mxCell id="q_g2" value="[mã khác 00]" style="{TXT}" vertex="1" parent="1"><mxGeometry x="565" y="653" width="150" height="20" as="geometry" /></mxCell>')
    C.append(f'<mxCell id="q_loop" value="loop" style="{FR}" vertex="1" parent="1"><mxGeometry x="210" y="850" width="400" height="105" as="geometry" /></mxCell>')
    C.append(f'<mxCell id="q_g3" value="[mỗi 3 giây, đến khi đơn hết chờ]" style="{TXT}" vertex="1" parent="1"><mxGeometry x="275" y="854" width="300" height="20" as="geometry" /></mxCell>')
    return C


def page(pid, name, cells, w, h):
    body = '\n'.join('        ' + c for c in cells)
    return (f'<diagram id="{pid}" name="{name}"><mxGraphModel dx="1280" dy="820" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{w}" pageHeight="{h}" math="0" shadow="0"><root><mxCell id="0" /><mxCell id="1" parent="0" />\n{body}\n</root></mxGraphModel></diagram>')


for name in ('36_Activity_ThanhToan_VNPAY', '37_Seq_ThanhToan_VNPAY'):
    for d in list(root.findall('diagram')):
        if d.get('name') == name:
            root.remove(d)
root.append(ET.fromstring(page('36_Activity_ThanhToan_VNPAY', '36_Activity_ThanhToan_VNPAY', act_page(), 1130, 1200)))
root.append(ET.fromstring(page('37_Seq_ThanhToan_VNPAY', '37_Seq_ThanhToan_VNPAY', seq_page(), 1230, 1090)))
root.set('pages', str(len(root.findall('diagram'))))
tree.write(F, encoding='utf-8', xml_declaration=True)
print('ok', len(root.findall('diagram')), 'trang')
