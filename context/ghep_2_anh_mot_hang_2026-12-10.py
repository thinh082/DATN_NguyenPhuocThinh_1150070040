import docx,sys,re,copy
from docx.shared import Cm
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.table import WD_TABLE_ALIGNMENT
d=docx.Document(sys.argv[1])
WP='{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}'
def figs():
    out=[]
    for p in d.paragraphs:
        m=re.match(r'Hình 3\.(\d+)\. ',p.text)
        if p.style.name=='DanhMucHinh' and m:
            img=p._p.getprevious()
            e=img.find('.//'+WP+'extent')
            out.append((int(m.group(1)),img,p._p,int(e.get('cx')),int(e.get('cy'))))
    return out
F=figs()
portrait={n:(img,cap) for n,img,cap,cx,cy in F if cy>cx*1.3}
pairs=[]; used=set()
for n,img,cap,cx,cy in F:
    if n in used or n not in portrait or n+1 not in portrait: continue
    img2,cap2=portrait[n+1]
    if cap.getnext() is img2:   # lien ke, khong co doan chen giua
        pairs.append((n,img,cap,img2,cap2)); used|={n,n+1}
def no_borders(tbl):
    tblPr=tbl.tblPr
    b=OxmlElement('w:tblBorders')
    for s in ('top','left','bottom','right','insideH','insideV'):
        e=OxmlElement(f'w:{s}'); e.set(qn('w:val'),'nil'); b.append(e)
    tblPr.append(b)
for n,img,cap,img2,cap2 in pairs:
    t=d.add_table(rows=1,cols=2)
    t.alignment=WD_TABLE_ALIGNMENT.CENTER
    no_borders(t._tbl)
    trPr=t.rows[0]._tr.get_or_add_trPr(); cs=OxmlElement('w:cantSplit'); trPr.append(cs)
    for c in t.rows[0].cells: c.width=Cm(7.8)
    img.addprevious(t._tbl)
    for c,(a,b) in zip(t.rows[0].cells,((img,cap),(img2,cap2))):
        for p in list(c._tc.findall(qn('w:p'))): c._tc.remove(p)
        c._tc.append(a); c._tc.append(b)
        # bo thut dong dau/khoang cach thua trong o
        for el in (a,b):
            pPr=el.find(qn('w:pPr'))
            if pPr is not None:
                for x in pPr.findall(qn('w:pageBreakBefore')): pPr.remove(x)
    print(f'ghep Hinh 3.{n} + 3.{n+1}')
d.save(sys.argv[2])
