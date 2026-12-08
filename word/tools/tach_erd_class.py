import json, math, re
from xml.sax.saxutils import escape

F = r'E:/Project/DATN_NguyenPhuocThinh_1150070040/word/SmartBus - So do UML va ERD.drawio'
FS = 17.3
CW = 0.5 * FS
CWB = 0.56 * FS
ROW = 30
HEAD = 36
GAP_Y = 45
GAP_X = 150
FONT = f'fontFamily=Times New Roman;fontSize={FS};fontColor=#000000;'

erd = json.load(open(r'E:/Project/DATN_NguyenPhuocThinh_1150070040/word/tools/erd.json', encoding='utf8'))
cls = json.load(open(r'E:/Project/DATN_NguyenPhuocThinh_1150070040/word/tools/cls.json', encoding='utf8'))
T = {t['name']: t for t in erd['tables'].values()}
C = {c['name']: c for c in cls['cls'].values()}


def q(v):
    return escape(v, {'"': '&quot;'})


def up(x, step=10):
    return int(math.ceil(x / step) * step)


class Page:
    def __init__(self, pid, name):
        self.pid, self.name, self.cells, self.n = pid, name, [], 0

    def nid(self, p):
        self.n += 1
        return f'{self.pid}_{p}{self.n}'

    def add(self, s):
        self.cells.append(s)

    def xml(self, w, h):
        body = '\n'.join(self.cells)
        return (f'  <diagram id="{self.pid}" name="{self.name}">\n'
                f'    <mxGraphModel dx="1280" dy="820" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{w}" pageHeight="{h}" math="0" shadow="0">\n'
                f'      <root>\n        <mxCell id="0" />\n        <mxCell id="1" parent="0" />\n{body}\n      </root>\n    </mxGraphModel>\n  </diagram>\n')


# ------------------------------------------------------------------ ERD
def erd_table(pg, name, rows, x, y, w):
    tid = pg.nid('t')
    h = HEAD + ROW * len(rows)
    pg.add(f'        <mxCell id="{tid}" value="{q(name)}" style="shape=table;startSize={HEAD};container=1;collapsible=0;childLayout=tableLayout;fixedRows=1;rowLines=0;fontStyle=1;align=center;resizeLast=1;strokeColor=#000000;fillColor=#FFFFFF;{FONT}html=1;" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" /></mxCell>')
    ids = {}
    for i, (k, v) in enumerate(rows):
        rid = pg.nid('r')
        ids[v] = rid
        bottom = 1 if k == 'PK' and (i + 1 < len(rows) and rows[i + 1][0] != 'PK') else 0
        pg.add(f'        <mxCell id="{rid}" value="" style="shape=tableRow;horizontal=0;startSize=0;swimlaneHead=0;swimlaneBody=0;fillColor=none;collapsible=0;dropTarget=0;points=[[0,0.5],[1,0.5]];portConstraint=eastwest;top=0;left=0;right=0;bottom={bottom};strokeColor=#000000;" vertex="1" parent="{tid}"><mxGeometry y="{HEAD + i * ROW}" width="{w}" height="{ROW}" as="geometry" /></mxCell>')
        pg.add(f'        <mxCell id="{pg.nid("k")}" value="{q(k)}" style="shape=partialRectangle;connectable=0;fillColor=none;top=0;left=0;bottom=0;right=1;strokeColor=#000000;fontStyle=1;overflow=hidden;whiteSpace=wrap;html=1;{FONT}align=center;" vertex="1" parent="{rid}"><mxGeometry width="48" height="{ROW}" as="geometry" /></mxCell>')
        pg.add(f'        <mxCell id="{pg.nid("v")}" value="{q(v)}" style="shape=partialRectangle;connectable=0;fillColor=none;top=0;left=0;bottom=0;right=0;align=left;spacingLeft=6;overflow=hidden;whiteSpace=wrap;html=1;{FONT}" vertex="1" parent="{rid}"><mxGeometry x="48" width="{w - 48}" height="{ROW}" as="geometry" /><mxRectangle width="{w - 48}" height="{ROW}" as="alternateBounds" /></mxCell>')
    return tid, ids, h


def erd_width(name, rows):
    return up(max(len(name) * CWB + 20, max(len(v) for _, v in rows) * CW + 48 + 18))


def erd_page(pid, title, columns, rels, extra_rows=None):
    pg = Page(pid, title)
    extra_rows = extra_rows or {}
    rows_of = {n: extra_rows.get(n) or [(k, v) for _, k, v in T[n]['rows']] for col in columns for n in col}
    x = 20
    ids = {}
    maxh = 0
    for col in columns:
        w = max(erd_width(n, rows_of[n]) for n in col)
        y = 20
        for n in col:
            tid, rid, h = erd_table(pg, n, rows_of[n], x, y, w)
            ids[n] = (tid, rid)
            y += h + GAP_Y
        maxh = max(maxh, y)
        x += w + GAP_X
    colof = {n: i for i, col in enumerate(columns) for n in col}
    seg = {}
    for (pn, pf), (cn, cf) in rels:
        src = ids[pn][1][pf]
        tgt = ids[cn][1][cf]
        if colof[pn] == colof[cn]:
            k = seg.get(colof[pn], 0); seg[colof[pn]] = k + 1
            sg = 22 + 22 * k
        else:
            sg = 30
        pg.add(f'        <mxCell id="{pg.nid("e")}" value="" style="edgeStyle=entityRelationEdgeStyle;segment={sg};html=1;endArrow=ERmany;startArrow=ERmandOne;endFill=0;startFill=0;rounded=0;strokeColor=#000000;{FONT}" edge="1" parent="1" source="{src}" target="{tgt}"><mxGeometry relative="1" as="geometry" /></mxCell>')
    return pg.xml(x, maxh)


VE_REF = [('PK', 'id'), ('FK', 'tuyenXeId'), ('', 'maVe')]
erdA = erd_page('erdA', '11a_ERD_NguoiDung_DonHang_Ve',
                [['NhomDoiTuong', 'NguoiDung', 'DonHang', 'ThanhToan'], ['HoSoUuTien', 'Ve', 'KhoaKySo']],
                [(('NhomDoiTuong', 'id'), ('HoSoUuTien', 'nhomDoiTuongId')),
                 (('NguoiDung', 'id'), ('HoSoUuTien', 'nguoiDungId')),
                 (('NguoiDung', 'id'), ('DonHang', 'nguoiDungId')),
                 (('DonHang', 'id'), ('ThanhToan', 'donHangId')),
                 (('DonHang', 'id'), ('Ve', 'donHangId')),
                 (('KhoaKySo', 'id'), ('Ve', 'khoaKySoId'))])
erdB = erd_page('erdB', '11b_ERD_VanHanh_SoatVe',
                [['TuyenXe', 'LoTrinh', 'ChuyenXe', 'PhienSoatVe', 'GoiSoatVe'], ['XeBuyt', 'Ve', 'LuotDi', 'NhatKyQuetVe', 'CanhBaoGianLan']],
                [(('TuyenXe', 'id'), ('LoTrinh', 'tuyenXeId')),
                 (('TuyenXe', 'id'), ('Ve', 'tuyenXeId')),
                 (('LoTrinh', 'id'), ('ChuyenXe', 'loTrinhId')),
                 (('XeBuyt', 'id'), ('ChuyenXe', 'xeBuytId')),
                 (('ChuyenXe', 'id'), ('PhienSoatVe', 'chuyenXeId')),
                 (('PhienSoatVe', 'id'), ('GoiSoatVe', 'phienSoatVeId')),
                 (('PhienSoatVe', 'id'), ('NhatKyQuetVe', 'phienSoatVeId')),
                 (('Ve', 'id'), ('NhatKyQuetVe', 'veId')),
                 (('Ve', 'id'), ('LuotDi', 'veId')),
                 (('NhatKyQuetVe', 'id'), ('LuotDi', 'nhatKyQuetVeId')),
                 (('NhatKyQuetVe', 'id'), ('CanhBaoGianLan', 'nhatKyQuetVeId'))],
                extra_rows={'Ve': VE_REF})

# ------------------------------------------------------------------ CLASS
LH = 1.25 * FS


def cls_box(pg, name, attrs, meths, x, y, w):
    cid = pg.nid('c')
    ha = up(len(attrs) * LH + 14, 2)
    hm = up(len(meths) * LH + 14, 2) if meths else 0
    h = HEAD + ha + hm
    pg.add(f'        <mxCell id="{cid}" value="{q(name)}" style="swimlane;fontStyle=1;align=center;verticalAlign=top;childLayout=stackLayout;horizontal=1;startSize={HEAD};horizontalStack=0;resizeParent=1;resizeParentMax=0;resizeLast=0;collapsible=0;marginBottom=0;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#000000;{FONT}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" /></mxCell>')
    style = f'text;strokeColor=#000000;fillColor=#FFFFFF;align=left;verticalAlign=top;spacingLeft=6;spacingRight=4;spacingTop=4;overflow=hidden;rotatable=0;points=[[0,0.5],[1,0.5]];portConstraint=eastwest;whiteSpace=wrap;html=1;{FONT}'
    pg.add(f'        <mxCell id="{pg.nid("a")}" value="{q("<br/>".join(attrs))}" style="{style}" vertex="1" parent="{cid}"><mxGeometry y="{HEAD}" width="{w}" height="{ha}" as="geometry" /></mxCell>')
    if meths:
        pg.add(f'        <mxCell id="{pg.nid("m")}" value="{q("<br/>".join(meths))}" style="{style}" vertex="1" parent="{cid}"><mxGeometry y="{HEAD + ha}" width="{w}" height="{hm}" as="geometry" /></mxCell>')
    return cid, h


def cls_page(pid, title, columns, rels, override=None):
    pg = Page(pid, title)
    override = override or {}
    data = {}
    for col in columns:
        for n in col:
            data[n] = override.get(n) or (C[n]['attrs'], C[n]['meths'])
    x = 20
    ids = {}
    maxh = 0
    for col in columns:
        w = up(max(max(len(n) * CWB + 20, max(len(t) for t in data[n][0] + data[n][1]) * CW + 22) for n in col))
        y = 20
        for n in col:
            cid, h = cls_box(pg, n, *data[n], x, y, w)
            ids[n] = cid
            y += h + GAP_Y + 15
        maxh = max(maxh, y)
        x += w + GAP_X
    for a, b, la, lb in rels:
        eid = pg.nid('e')
        pg.add(f'        <mxCell id="{eid}" value="" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;endArrow=none;strokeColor=#000000;{FONT}" edge="1" parent="1" source="{ids[a]}" target="{ids[b]}"><mxGeometry relative="1" as="geometry" /></mxCell>')
        for pos, lab in ((-0.8, la), (0.8, lb)):
            pg.add(f'        <mxCell id="{pg.nid("l")}" value="{q(lab)}" style="edgeLabel;html=1;align=center;verticalAlign=middle;resizable=0;points=[];{FONT}labelBackgroundColor=#FFFFFF;" vertex="1" connectable="0" parent="{eid}"><mxGeometry x="{pos}" y="-12" relative="1" as="geometry"><mxPoint as="offset" /></mxGeometry></mxCell>')
    return pg.xml(x, maxh)


E = {(cls['cls'][e['s']]['name'], cls['cls'][e['t']]['name']): (e.get('ls'), e.get('lt')) for e in cls['edges'].values()}


def rel(a, b):
    la, lb = E[(a, b)]
    return (a, b, la, lb)


clsA = cls_page('clsA', '10a_Class_NguoiDung_DonHang_Ve',
                [['NguoiDung', 'HoSoUuTien'], ['DonHang', 'Ve', 'KhoaKySo']],
                [rel('NguoiDung', 'HoSoUuTien'), rel('NguoiDung', 'DonHang'), rel('DonHang', 'Ve'), rel('KhoaKySo', 'Ve')])
clsB = cls_page('clsB', '10b_Class_VanHanh_SoatVe',
                [['TuyenXe', 'ChuyenXe', 'PhienSoatVe'], ['Ve', 'LuotDi', 'NhatKyQuetVe', 'CanhBaoGianLan']],
                [rel('TuyenXe', 'Ve'), rel('TuyenXe', 'ChuyenXe'), rel('ChuyenXe', 'PhienSoatVe'), rel('PhienSoatVe', 'NhatKyQuetVe'),
                 rel('NhatKyQuetVe', 'CanhBaoGianLan'), rel('NhatKyQuetVe', 'LuotDi'), rel('Ve', 'LuotDi')],
                override={'Ve': (['+Id:long', '+MaVe:Guid', '+TuyenXeId:int'], [])})

s = open(F, encoding='utf8').read()
for n in ('10a_Class_NguoiDung_DonHang_Ve', '10b_Class_VanHanh_SoatVe', '11a_ERD_NguoiDung_DonHang_Ve', '11b_ERD_VanHanh_SoatVe'):
    s = re.sub(r'\s*<diagram [^>]*name="' + n + r'"[^>]*>.*?</diagram>', '', s, flags=re.S)
s = s.replace('</mxfile>', erdA + erdB + clsA + clsB + '</mxfile>')
open(F, 'w', encoding='utf8').write(s)
print('ok')
