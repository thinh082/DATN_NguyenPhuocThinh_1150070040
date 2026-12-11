import docx,sys
from docx.oxml.ns import qn
d=docx.Document(sys.argv[1]); P=d.paragraphs
MAXH=float(sys.argv[3])*360000
WP='{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}'
A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
n=0
for i,p in enumerate(P):
    if (p.style.name=='DanhMucSoDo' and 'Lưu đồ' in p.text) or p.style.name=='DanhMucHinh':
        img=P[i-1]._p
        e=img.find('.//'+WP+'extent'); cx,cy=int(e.get('cx')),int(e.get('cy'))
        if cy<=MAXH: continue
        s=MAXH/cy; nx,ny=int(cx*s),int(cy*s)
        e.set('cx',str(nx)); e.set('cy',str(ny))
        for x in img.iter(A+'ext'):
            if x.get('cx')==str(cx): x.set('cx',str(nx)); x.set('cy',str(ny))
        n+=1
print('thu nho',n,'hinh')
d.save(sys.argv[2])
