"""Sinh lai 4 trang ERD + 4 trang Class tu schema CSDL that (word/tools/schema_2026-12-09)."""
import json, math, os, re, collections
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.abspath(__file__))
SCH = os.path.join(ROOT, 'schema_2026-12-09')
F = os.path.join(os.path.dirname(ROOT), 'SmartBus - So do UML va ERD.drawio')

FS = 17.3
CW = 0.5 * FS
CWB = 0.58 * FS
ROW = 30
HEAD = 36
GAP_Y = 50
GAP_X = 200
MARGIN = 44
FONT = f'fontFamily=Times New Roman;fontSize={FS};fontColor=#000000;'

# ---------------- schema ----------------
COLS = collections.OrderedDict()
for line in open(os.path.join(SCH, 'db_cols.txt'), encoding='utf-8', errors='replace'):
    p = line.strip().split('|')
    if len(p) >= 4 and p[0] != 'sysdiagrams':
        COLS.setdefault(p[0], collections.OrderedDict())[p[1]] = (p[2], p[3] == 'YES')
FKS = []
for line in open(os.path.join(SCH, 'fks.txt'), encoding='utf-8'):
    p = line.strip().split('|')
    if len(p) == 3:
        FKS.append((p[0], p[1].split(','), p[2]))
# chi muc duy nhat co dieu kien (khong phai IS NOT NULL) -> khong coi la UQ
COND_UQ = {('ThanhToan', 'donHangId'), ('LuotDi', 'veId'), ('PhienSoatVe', 'thietBiSoatVeId')}
PK, UQ = {}, collections.defaultdict(set)
for line in open(os.path.join(SCH, 'uq.txt'), encoding='utf-8'):
    p = line.strip().split('|')
    if len(p) < 4 or p[0] == 'sysdiagrams':
        continue
    cols = p[2].split(',')
    if p[1] == '1':
        PK[p[0]] = cols
    elif len(cols) == 1 and (p[0], cols[0]) not in COND_UQ:
        UQ[p[0]].add(cols[0])
ENT = json.load(open(os.path.join(SCH, 'entities.json'), encoding='utf-8'))
TYPES = {t: {n: ty for n, ty in props} for t, props in ENT.items()}

FKCOL = collections.defaultdict(set)
for c, cols, _ in FKS:
    # cot dau cua FK la cot noi; FK nhieu cot (LuotDi->Ve, NhatKyQuetVe->PhienSoatVe...) danh dau tat ca
    for x in cols:
        FKCOL[c].add(x)

ATTRS = {
    'TinhThanh': ['ten', 'loai'],
    'PhuongXa': ['ten', 'loai'],
    'NguoiDung': ['hoTen', 'matKhauBam', 'vaiTro', 'trangThai', 'phuongThucXacThuc', 'cccdMaHoa'],
    'NhomDoiTuong': ['tenNhom', 'canXacMinh', 'trangThai'],
    'HoSoUuTien': ['duongDanMinhChung', 'trangThai', 'hieuLucTu', 'hieuLucDen'],
    'TepMinhChung': ['tenFileLuu', 'loaiFile', 'daGanHoSo'],
    'LoaiVe': ['tenLoai', 'trangThai'],
    'GiaVe': ['giaGoc', 'soTienMienGiam', 'phanTramHoan', 'trangThai'],
    'DonHang': ['tongGiaGoc', 'tongMienGiam', 'trangThai', 'hetHanLuc'],
    'ChiTietDonHang': ['soLuong', 'donGiaGoc', 'mienGiamMoiVe', 'tuThuTu', 'denThuTu', 'soVungDiQua'],
    'ThanhToan': ['congThanhToan', 'maGiaoDichCong', 'soTien', 'trangThai'],
    'SuKienThanhToan': ['congThanhToan', 'maSuKienCong', 'chuKyHopLe', 'trangThaiXuLy'],
    'CauHinhCongThanhToan': ['maWebsite', 'urlThanhToan', 'urlIpn', 'biMatMaHoa', 'moiTruong'],
    'KhoaKySo': ['thuatToan', 'khoaCongKhaiPem', 'hetHanLuc', 'trangThai'],
    'Ve': ['duLieuDaKy', 'chuKy', 'biMatTotpMaHoa', 'hetHanLuc', 'trangThai'],
    'NhatKyThuHoiVe': ['hanhDong', 'lyDo', 'ngayTao'],
    'YeuCauHuyVe': ['soTienHoan', 'phanTramHoan', 'soTaiKhoanMaHoa', 'trangThai', 'maGiaoDichHoan'],
    'ChinhSachMienPhi': ['ten', 'hieuLucTu', 'hieuLucDen', 'yeuCauXacThuc'],
    'TuyenXe': ['tenTuyen', 'gioBatDau', 'gioKetThuc', 'cuLyKm', 'trangThai'],
    'LoTrinh': ['chieu', 'phienBan', 'hieuLucTu', 'hieuLucDen'],
    'TramDung': ['tenTram', 'viDo', 'kinhDo'],
    'LoTrinhTramDung': ['thuTu', 'khoangCachTuDauKm'],
    'MocLoTrinh': ['thuTu', 'tenDiem', 'vung'],
    'MucGiaChang': ['bac', 'giaGoc'],
    'XeBuyt': ['sucChua', 'trangThai'],
    'ChuyenXe': ['gioKhoiHanhDuKien', 'gioKetThucDuKien', 'trangThai'],
    'ThietBiSoatVe': ['tenThietBi', 'lanDongBoCuoi', 'trangThai'],
    'PhienSoatVe': ['batDauLuc', 'ketThucLuc'],
    'GoiSoatVe': ['danhSachVeHopLe', 'hetHanLuc'],
    'XuLySuKienOffline': ['bamDuLieu', 'ketQua', 'maLyDo'],
    'LoDongBo': ['soSuKienKhaiBao', 'soSuKienDaXuLy', 'trangThai'],
    'NhatKyQuetVe': ['soThuTuThietBi', 'buocThoiGian', 'cheDo', 'ketQuaTaiThietBi', 'maLyDo'],
    'LuotDi': ['buocThoiGian', 'trangThai', 'congNhanLuc'],
    'CanhBaoGianLan': ['maCanhBao', 'trangThai', 'ketLuan'],
}

METHODS = {
    'NguoiDung': ['dangKy()', 'dangNhap()', 'capNhatThongTin()', 'xacThucDinhDanh()', 'capNhatTrangThai()'],
    'HoSoUuTien': ['nopHoSoUuTien()', 'duyetHoSoUuTien()', 'layHoSoCuaToi()'],
    'TepMinhChung': ['taiLenMinhChung()'],
    'NhomDoiTuong': ['layNhomUuTien()', 'LuuNhomDoiTuong()'],
    'TinhThanh': ['layTinhThanh()'],
    'PhuongXa': ['layPhuongXa()'],
    'DonHang': ['taoDonHang()', 'thanhToanDonHang()', 'thanhToanGiaLap()'],
    'ChiTietDonHang': ['tinhGiaChang()'],
    'GiaVe': ['layDanhSachBieuGia()', 'CapNhatGiaVe()'],
    'ThanhToan': ['TaoUrlThanhToanAsync()', 'LayTrangThaiAsync()'],
    'SuKienThanhToan': ['XuLyIpnAsync()'],
    'CauHinhCongThanhToan': ['LayAsync()', 'NapCauHinhVnPayAsync()'],
    'KhoaKySo': ['XacThucChuKy()'],
    'Ve': ['phatHanhVe()', 'layChiTietVeQrDong()', 'khoaVe()', 'MoKhoaVe()'],
    'NhatKyThuHoiVe': [],
    'YeuCauHuyVe': ['layDieuKienHuy()', 'huyVe()', 'DaHoanTien()', 'TuChoiHoanTien()'],
    'ChinhSachMienPhi': ['TuyenMienPhiAsync()', 'LaMienPhi()'],
    'TuyenXe': ['layDanhSachTuyenXe()', 'layChiTietTuyenXe()', 'luuTuyenXe()'],
    'LoTrinh': ['TaoLoTrinh()', 'CapNhatLoTrinh()', 'ChiTietLoTrinh()'],
    'TramDung': ['layDanhSachTramDung()', 'luuTramDung()'],
    'MocLoTrinh': ['layMocChang()'],
    'MucGiaChang': ['TinhVung()', 'TinhBac()'],
    'XeBuyt': ['luuXeBuyt()', 'layThongTinQrDanXe()'],
    'ChuyenXe': ['TaoChuyen()', 'TrangThaiChuyen()', 'KhoiTaoChuyenNgayMoi()'],
    'ThietBiSoatVe': ['LuuThietBiSoatVe()'],
    'PhienSoatVe': ['batDauPhienSoatVe()', 'ketThucPhienSoatVe()'],
    'GoiSoatVe': ['layGoiDuLieuNgoaiTuyen()'],
    'XuLySuKienOffline': ['XuLy()'],
    'LoDongBo': ['dongBoLoNhatKy()'],
    'NhatKyQuetVe': ['xacThucVe()', 'traCuuKhancCap()', 'xacNhanThuCong()'],
    'LuotDi': ['layLichSuLuotDi()', 'thongKeLuotDiTheoTuyen()'],
    'CanhBaoGianLan': ['layDanhSachCanhBaoGianLan()', 'XuLyCanhBao()'],
    'LoaiVe': [], 'LoTrinhTramDung': [],
}

# trang: (pid, ten, cot bo tri, bang tham chieu tu trang khac)
PAGES = [
    ('A', 'NguoiDung_DinhDanh', [['TinhThanh', 'PhuongXa'], ['NguoiDung'], ['NhomDoiTuong', 'HoSoUuTien', 'TepMinhChung']], []),
    ('B', 'DonHang_ThanhToan_Ve', [['NguoiDung', 'NhomDoiTuong', 'LoaiVe', 'KhoaKySo', 'TuyenXe', 'LoTrinh'],
                                   ['DonHang', 'ChiTietDonHang', 'GiaVe', 'ThanhToan', 'SuKienThanhToan'],
                                   ['Ve', 'NhatKyThuHoiVe', 'YeuCauHuyVe', 'CauHinhCongThanhToan']],
     ['NguoiDung', 'NhomDoiTuong', 'TuyenXe', 'LoTrinh']),
    ('C', 'MangLuoi_GiaVung', [['ChinhSachMienPhi', 'TuyenXe', 'MucGiaChang'], ['LoTrinh', 'MocLoTrinh', 'LoTrinhTramDung'], ['TramDung', 'XeBuyt', 'ChuyenXe']], []),
    ('D', 'SoatVe_DongBo', [['NguoiDung', 'ChuyenXe', 'ThietBiSoatVe', 'LoDongBo'], ['PhienSoatVe', 'GoiSoatVe', 'XuLySuKienOffline'],
                            ['NhatKyQuetVe', 'LuotDi', 'CanhBaoGianLan', 'Ve']],
     ['NguoiDung', 'ChuyenXe', 'Ve']),
]
ERD_NAME = {'A': '11a_ERD_NguoiDung_DinhDanh', 'B': '11b_ERD_DonHang_ThanhToan_Ve', 'C': '11c_ERD_MangLuoi_GiaVung', 'D': '11d_ERD_SoatVe_DongBo'}
CLS_NAME = {'A': '10a_Class_NguoiDung_DinhDanh', 'B': '10b_Class_DonHang_ThanhToan_Ve', 'C': '10c_Class_MangLuoi_GiaVung', 'D': '10d_Class_SoatVe_DongBo'}


def q(v):
    return escape(v, {'"': '&quot;'})


def up(x, step=10):
    return int(math.ceil(x / step) * step)


def erd_rows(t, ref):
    pk = PK[t]
    if ref:
        rows = [('PK', c) for c in pk]
        name_col = next((c for c in ('tenTuyen', 'hoTen', 'tenNhom', 'tenLoTrinh', 'gioKhoiHanhDuKien', 'maVe') if c in COLS[t]), None)
        if name_col:
            rows.append(('', name_col))
        return rows
    rows = []
    for c in COLS[t]:
        k = []
        if c in pk:
            k.append('PK')
        if c in FKCOL[t]:
            k.append('FK')
        if c in UQ[t] and c not in pk:
            k.append('UQ')
        if k or c in ATTRS.get(t, []):
            rows.append((','.join(k), c))
    return rows


def ctype(t, c):
    ty = TYPES.get(t, {}).get(c)
    if ty is None:
        return COLS[t][c][0]
    return ty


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


def erd_table(pg, name, rows, x, y, w, kw, ref):
    tid = pg.nid('t')
    h = HEAD + ROW * len(rows)
    dash = 'dashed=1;dashPattern=8 4;' if ref else ''
    pg.add(f'        <mxCell id="{tid}" value="{q(name)}" style="shape=table;startSize={HEAD};container=1;collapsible=0;childLayout=tableLayout;fixedRows=1;rowLines=0;fontStyle=1;align=center;resizeLast=1;strokeColor=#000000;fillColor=#FFFFFF;{dash}{FONT}html=1;" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" /></mxCell>')
    ids = {}
    npk = sum(1 for k, _ in rows if 'PK' in k)
    for i, (k, v) in enumerate(rows):
        rid = pg.nid('r')
        ids[v] = rid
        bottom = 1 if i == npk - 1 and i + 1 < len(rows) else 0
        pg.add(f'        <mxCell id="{rid}" value="" style="shape=tableRow;horizontal=0;startSize=0;swimlaneHead=0;swimlaneBody=0;fillColor=none;collapsible=0;dropTarget=0;points=[[0,0.5],[1,0.5]];portConstraint=eastwest;top=0;left=0;right=0;bottom={bottom};strokeColor=#000000;" vertex="1" parent="{tid}"><mxGeometry y="{HEAD + i * ROW}" width="{w}" height="{ROW}" as="geometry" /></mxCell>')
        pg.add(f'        <mxCell id="{pg.nid("k")}" value="{q(k)}" style="shape=partialRectangle;connectable=0;fillColor=none;top=0;left=0;bottom=0;right=1;strokeColor=#000000;fontStyle=1;overflow=hidden;whiteSpace=wrap;html=1;{FONT}align=center;" vertex="1" parent="{rid}"><mxGeometry width="{kw}" height="{ROW}" as="geometry" /></mxCell>')
        under = 'fontStyle=4;' if 'PK' in k else ''
        pg.add(f'        <mxCell id="{pg.nid("v")}" value="{q(v)}" style="shape=partialRectangle;connectable=0;fillColor=none;top=0;left=0;bottom=0;right=0;align=left;spacingLeft=6;overflow=hidden;whiteSpace=wrap;html=1;{FONT}{under}" vertex="1" parent="{rid}"><mxGeometry x="{kw}" width="{w - kw}" height="{ROW}" as="geometry" /><mxRectangle width="{w - kw}" height="{ROW}" as="alternateBounds" /></mxCell>')
    return tid, ids, h



class Router:
    """Duong noi vuong goc: di trong khe giua cac cot, cot xa nhau thi di vong phia tren."""

    def __init__(self, columns, pos, size, top):
        self.cols = columns
        self.colof = {n: i for i, col in enumerate(columns) for n in col}
        self.cx = [(pos[col[0]][0], pos[col[0]][0] + max(pos[n][2] for n in col)) for col in columns]
        self.lane = collections.Counter()
        self.bus = 0
        self.top = top

    def gapx(self, g):
        if g < 0:
            left, right = 0, self.cx[0][0]
        elif g >= len(self.cx) - 1:
            left, right = self.cx[-1][1], self.cx[-1][1] + GAP_X
        else:
            left, right = self.cx[g][1], self.cx[g + 1][0]
        k = self.lane[g]
        self.lane[g] += 1
        n = max(1, int((right - left - 2 * MARGIN) // 12) + 1)
        return left + MARGIN + 12 * (k % n)

    def route(self, a, ay, b, by):
        ca, cb = self.colof[a], self.colof[b]
        if ca == cb:
            g = ca if ca < len(self.cols) - 1 else ca - 1
            side = 1 if g == ca else 0
            x = self.gapx(g)
            return side, side, [(x, ay), (x, by)]
        sa = 1 if cb > ca else 0
        sb = 1 - sa
        if abs(ca - cb) == 1:
            x = self.gapx(min(ca, cb))
            return sa, sb, [(x, ay), (x, by)]
        g1 = ca if cb > ca else ca - 1
        g2 = cb - 1 if cb > ca else cb
        x1, x2 = self.gapx(g1), self.gapx(g2)
        y = self.top - 14 - 10 * self.bus
        self.bus += 1
        return sa, sb, [(x1, ay), (x1, y), (x2, y), (x2, by)]


def pts(points):
    return '<Array as="points">' + ''.join(f'<mxPoint x="{x}" y="{y}" />' for x, y in points) + '</Array>'


def layout(columns, size, top=20):
    pos, x, maxh = {}, 20, 0
    for col in columns:
        w = max(size[n][0] for n in col)
        y = top
        for n in col:
            pos[n] = (x, y, w)
            y += size[n][1] + GAP_Y
        maxh = max(maxh, y)
        x += w + GAP_X
    return pos, x, maxh


def page_fks(names):
    s = set(names)
    return [(c, cols, p) for c, cols, p in FKS if c in s and p in s]


def nullable(t, c):
    return COLS[t][c][1]


def far_count(columns, edges):
    colof = {n: i for i, col in enumerate(columns) for n in col}
    return sum(1 for c, p in edges if abs(colof[c] - colof[p]) > 1)


def erd_page(key):
    _, _, columns, refs = next(p for p in PAGES if p[0] == key)
    pg = Page('erd' + key, ERD_NAME[key])
    names = [n for col in columns for n in col]
    rows = {n: erd_rows(n, n in refs) for n in names}
    size, kws = {}, {}
    for n in names:
        kw = max(48, up(max(len(k) for k, _ in rows[n]) * CWB + 16, 2))
        w = up(max(len(n) * CWB + 30, max(len(v) for _, v in rows[n]) * CW + kw + 22))
        size[n] = (w, HEAD + ROW * len(rows[n]))
        kws[n] = kw
    fks = [(c, cols[0], p) for c, cols, p in page_fks(names) if c not in refs and cols[0] in dict((v, k) for k, v in rows[c])]
    top = 30 + 10 * far_count(columns, [(c, p) for c, _, p in fks])
    pos, W, H = layout(columns, size, top)
    ids = {}
    for n in names:
        x, y, w = pos[n]
        ids[n] = erd_table(pg, n, rows[n], x, y, w, kws[n], n in refs)[1]
    rt = Router(columns, pos, size, top)
    rowy = lambda n, c: pos[n][1] + HEAD + ROW * [v for _, v in rows[n]].index(c) + ROW / 2
    for c, fk, p in fks:
        sa, sb, points = rt.route(p, rowy(p, PK[p][0]), c, rowy(c, fk))
        start = 'ERzeroToOne' if nullable(c, fk) else 'ERmandOne'
        end = 'ERzeroToOne' if fk in UQ[c] else 'ERzeroToMany'
        pg.add(f'        <mxCell id="{pg.nid("e")}" value="" style="edgeStyle=none;html=1;rounded=0;endArrow={end};startArrow={start};endFill=0;startFill=0;endSize=12;startSize=12;strokeColor=#000000;exitX={sa};exitY=0.5;exitDx=0;exitDy=0;entryX={sb};entryY=0.5;entryDx=0;entryDy=0;{FONT}" edge="1" parent="1" source="{ids[p][PK[p][0]]}" target="{ids[c][fk]}"><mxGeometry relative="1" as="geometry">{pts(points)}</mxGeometry></mxCell>')
    return pg.xml(W + 20, H)


LH = 1.25 * FS


def cls_lines(n, ref):
    if ref:
        attrs = [f'+{c}: {ctype(n, c)}' for c in PK[n]]
        return attrs, []
    attrs = [f'+{c}: {ctype(n, c)}' for _, c in erd_rows(n, False)]
    meths = ['+' + m for m in METHODS.get(n, [])]
    return attrs, meths


def cls_page(key):
    _, _, columns, refs = next(p for p in PAGES if p[0] == key)
    pg = Page('cls' + key, CLS_NAME[key])
    names = [n for col in columns for n in col]
    data = {n: cls_lines(n, n in refs) for n in names}
    nout = collections.Counter(p for c, cols, p in page_fks(names) if c not in refs)
    size = {}
    for n in names:
        a, m = data[n]
        w = up(max(len(n) * CWB + 30, max(len(t) for t in a + m + ['']) * CW + 26))
        ha = up(len(a) * LH + 14, 2)
        hm = up(len(m) * LH + 14, 2) if m else 16
        need = 12 + nout[n] * (LH + 4) + 8 - ha
        hm = max(hm, up(need, 2))
        size[n] = (w, HEAD + ha + hm, ha, hm)
    attrn = {n: [t[1:].split(':')[0] for t in data[n][0]] for n in names}
    fks, seen = [], set()
    for c, cols, p in page_fks(names):
        fk = cols[0]
        if c in refs or (c, p, fk) in seen or fk not in attrn[c]:
            continue
        seen.add((c, p, fk))
        fks.append((c, fk, p))
    top = 30 + 10 * far_count(columns, [(c, p) for c, _, p in fks])
    pos, W, H = layout(columns, {n: (size[n][0], size[n][1]) for n in names}, top)
    style = f'text;strokeColor=#000000;fillColor=#FFFFFF;align=left;verticalAlign=top;spacingLeft=6;spacingRight=4;spacingTop=4;overflow=hidden;rotatable=0;points=[[0,0.5],[1,0.5]];portConstraint=eastwest;whiteSpace=wrap;html=1;{FONT}'
    ids = {}
    for n in names:
        x, y, w = pos[n]
        _, h, ha, hm = size[n]
        cid = pg.nid('c')
        ids[n] = cid
        dash = 'dashed=1;dashPattern=8 4;' if n in refs else ''
        pg.add(f'        <mxCell id="{cid}" value="{q(n)}" style="swimlane;fontStyle=1;align=center;verticalAlign=top;childLayout=stackLayout;horizontal=1;startSize={HEAD};horizontalStack=0;resizeParent=1;resizeParentMax=0;resizeLast=0;collapsible=0;marginBottom=0;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#000000;{dash}{FONT}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" /></mxCell>')
        a, m = data[n]
        pg.add(f'        <mxCell id="{pg.nid("a")}" value="{q("<br/>".join(a))}" style="{style}{dash}" vertex="1" parent="{cid}"><mxGeometry y="{HEAD}" width="{w}" height="{ha}" as="geometry" /></mxCell>')
        pg.add(f'        <mxCell id="{pg.nid("m")}" value="{q("<br/>".join(m))}" style="{style}{dash}" vertex="1" parent="{cid}"><mxGeometry y="{HEAD + ha}" width="{w}" height="{hm}" as="geometry" /></mxCell>')
    rt = Router(columns, pos, {n: (size[n][0], size[n][1]) for n in names}, top)
    rel = lambda n, c: HEAD + 4 + LH * attrn[n].index(c) + LH / 2
    slot = collections.Counter()
    for c, fk, p in fks:
        side_p = 1 if rt.colof[c] >= rt.colof[p] else 0
        if rt.colof[c] == rt.colof[p] and rt.colof[p] == len(columns) - 1:
            side_p = 0
        k = slot[(p, side_p)]
        slot[(p, side_p)] += 1
        ya, yb = HEAD + 12 + k * (LH + 4), rel(c, fk)
        sa, sb, points = rt.route(p, pos[p][1] + ya, c, pos[c][1] + yb)
        la, lb = '1', '1..*'  # quy chuan MAU_STYLE: Class chi dung boi so 1 va 1..*
        eid = pg.nid('e')
        pg.add(f'        <mxCell id="{eid}" value="" style="edgeStyle=none;html=1;rounded=0;endArrow=none;strokeColor=#000000;exitX={sa};exitY={ya / size[p][1]:.4f};exitDx=0;exitDy=0;exitPerimeter=0;entryX={sb};entryY={yb / size[c][1]:.4f};entryDx=0;entryDy=0;entryPerimeter=0;{FONT}" edge="1" parent="1" source="{ids[p]}" target="{ids[c]}"><mxGeometry relative="1" as="geometry">{pts(points)}</mxGeometry></mxCell>')
        for ps, lab, dx in ((-1, la, 20 if sa else -20), (1, lb, 20 if sb else -20)):
            pg.add(f'        <mxCell id="{pg.nid("l")}" value="{q(lab)}" style="edgeLabel;html=1;align=center;verticalAlign=middle;resizable=0;points=[];fontFamily=Times New Roman;fontSize=15;fontColor=#000000;labelBackgroundColor=#FFFFFF;" vertex="1" connectable="0" parent="{eid}"><mxGeometry x="{ps}" y="0" relative="1" as="geometry"><mxPoint as="offset" x="{dx}" y="-10" /></mxGeometry></mxCell>')
    return pg.xml(W + 20, H)


if __name__ == '__main__':
    own = [n for p in PAGES for col in p[2] for n in col if n not in p[3]]
    assert sorted(own) == sorted(COLS), (set(COLS) - set(own), [n for n in own if own.count(n) > 1])
    s = open(F, encoding='utf8').read()
    old = ['10a_Class_NguoiDung_DonHang_Ve', '10b_Class_VanHanh_SoatVe', '11a_ERD_NguoiDung_DonHang_Ve', '11b_ERD_VanHanh_SoatVe']
    for n in old + list(ERD_NAME.values()) + list(CLS_NAME.values()):
        s = re.sub(r'\s*<diagram [^>]*name="' + n + r'"[^>]*>.*?</diagram>', '', s, flags=re.S)
    new = ''.join(erd_page(k) for k in 'ABCD') + ''.join(cls_page(k) for k in 'ABCD')
    s = s.replace('</mxfile>', new + '</mxfile>')
    open(F, 'w', encoding='utf8').write(s)
    print('ok', len(own), 'bang')
