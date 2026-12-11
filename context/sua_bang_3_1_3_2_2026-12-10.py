import docx,sys,copy,re
from docx.shared import Pt
from docx.oxml.ns import qn
d=docx.Document(sys.argv[1])
log=[]
def set_cell(cell,text):
    ps=cell.paragraphs
    ps[0].runs[0].text=text
    for r in ps[0].runs[1:]: r._r.getparent().remove(r._r)
    for p in ps[1:]: p._p.getparent().remove(p._p)
# 1. xoa doan rang buoc
for p in d.paragraphs:
    if p.text.startswith('Các ràng buộc chống trùng lặp'):
        p._p.getparent().remove(p._p); log.append('xoa doan rang buoc')
# 2. Bang 3.1
t31=next(t for t in d.tables if t.rows[0].cells[0].text.strip()=='Hạng mục')
for r in list(t31.rows):
    if r.cells[0].text.strip().startswith(('Kiểm thử tích hợp Backend','Ứng dụng di động (Client)','Web quản trị (Admin)')):
        r._tr.getparent().remove(r._tr); log.append('bo dong '+r.cells[0].text.strip()[:30])
# 3. Bang 3.2
t=next(t for t in d.tables if t.rows[0].cells[0].text.strip()=='Mã TC')
rows={r.cells[0].text.strip():r for r in t.rows[1:]}
r11=rows['TC-11']
vals=['TC-11','Thanh toán đơn hàng: chống gửi lặp và thanh toán VNPAY sandbox',
 'Gửi lặp cùng mã yêu cầu khi tạo đơn và thanh toán; thanh toán thẻ NCB thử nghiệm qua VNPAY (đơn 20347), hủy giao dịch trên trang VNPAY (đơn 20348), gửi lại thông báo IPN đã xử lý',
 'Chỉ tạo 1 đơn, 1 giao dịch thành công và phát hành đúng số vé; mã 00: đơn đã thanh toán, phát hành 1 vé; mã 24: giao dịch thất bại, đơn giữ chờ thanh toán; IPN gửi lại: trả mã 02, không phát hành thêm vé',
 'Không tạo trùng đơn hay phát hành dư vé; VNPAY gọi IPN cho cả hai giao dịch, kết quả đúng như mong đợi','Pass']
for c,v in zip(r11.cells,vals): set_cell(c,v)
rows['TC-17']._tr.getparent().remove(rows['TC-17']._tr)
for k,r in enumerate(t.rows[1:],1):
    p=r.cells[0].paragraphs[0]; p.runs[0].text=f'TC-{k:02d}'
    for x in p.runs[1:]: x._r.getparent().remove(x._r)
n=len(t.rows)-1; log.append(f'Bang 3.2: gop TC-11+TC-17, danh so lai TC-01..TC-{n:02d}')
# style giong Bang 3.1: co chu 11, tieu de can trai, bo can giua
for r in t.rows:
    for c in r.cells:
        for p in c.paragraphs:
            p.alignment=None
            for x in p.runs: x.font.size=Pt(11)
# lay dinh dang doan (spacing) tu Bang 3.1
ref_ppr=t31.rows[1].cells[1].paragraphs[0]._p.pPr
for r in t.rows:
    for c in r.cells:
        for p in c.paragraphs:
            if ref_ppr is not None:
                if p._p.pPr is not None: p._p.remove(p._p.pPr)
                p._p.insert(0,copy.deepcopy(ref_ppr))
for c in t.rows[0].cells:
    for p in c.paragraphs:
        p.paragraph_format.keep_with_next=True
        for x in p.runs: x.bold=True
# cot dau in dam nhu Bang 3.1
for r in t.rows[1:]:
    for x in r.cells[0].paragraphs[0].runs: x.bold=True
# doan dan
for p in d.paragraphs:
    if 'Bảng 3.2 trình bày 17 trường hợp' in p.text:
        p.runs[0].text=re.sub(r'.*',lambda m:'',p.runs[0].text,count=0) if False else p.runs[0].text
        full=p.text.replace('17 trường hợp',f'{n} trường hợp').replace('hủy vé – hoàn tiền, thanh toán VNPAY sandbox','thanh toán (chống gửi lặp và VNPAY sandbox)')
        p.runs[0].text=full
        for x in p.runs[1:]: x._r.getparent().remove(x._r)
        log.append('sua doan dan Bang 3.2')
    if '(TC-17, Bảng 3.2;' in p.text:
        for x in p.runs:
            if 'TC-17' in x.text: x.text=x.text.replace('TC-17','TC-11'); log.append('TC-17 -> TC-11 o 3.2')
d.save(sys.argv[2]); print('\n'.join(log))

# do rong cot Bang 3.2
from docx.shared import Cm
d=docx.Document(sys.argv[2])
t=next(t for t in d.tables if t.rows[0].cells[0].text.strip()=='Mã TC')
W=[1.8,2.6,3.2,3.2,3.2,1.8]
grid=t._tbl.tblGrid
for gc,w in zip(grid.findall(qn('w:gridCol')),W): gc.set(qn('w:w'),str(int(w*567)))
for r in t.rows:
    for c,w in zip(r.cells,W): c.width=Cm(w)
tblPr=t._tbl.tblPr
lay=tblPr.find(qn('w:tblLayout'))
if lay is None:
    from docx.oxml import OxmlElement
    lay=OxmlElement('w:tblLayout'); tblPr.append(lay)
lay.set(qn('w:type'),'fixed')
tw=tblPr.find(qn('w:tblW'))
if tw is not None: tw.set(qn('w:type'),'dxa'); tw.set(qn('w:w'),str(int(sum(W)*567)))
d.save(sys.argv[2]); print('chinh do rong cot Bang 3.2 (fixed)')
