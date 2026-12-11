import docx,sys,re
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph
d=docx.Document(sys.argv[1]); P=d.paragraphs
A='http://schemas.openxmlformats.org/drawingml/2006/main'
PIC='http://schemas.openxmlformats.org/drawingml/2006/picture'
# 1. xoa doan + luu do 2.26 + chu thich
i=[k for k,p in enumerate(P) if p.style.name=='DanhMucSoDo' and p.text.startswith('Sơ đồ 2.26. Lưu đồ thuật toán tính giá')][0]
assert P[i-2].text.startswith('Sơ đồ 2.26 mô tả') and P[i-1]._p.findall('.//{%s}blip'%A)
for k in (i,i-1,i-2): P[k]._p.getparent().remove(P[k]._p)
# 2. danh so lai so do
body=d.element.body
pars=[Paragraph(e,d) for e in body.iter(qn('w:p'))]
caps=[p for p in pars if p.style.name=='DanhMucSoDo' and re.match(r'Sơ đồ 2\.\d+\. ',p.text)]
mp={}
for k,p in enumerate(caps,1):
    m=re.match(r'Sơ đồ 2\.(\d+)\. ',p.text); mp[int(m.group(1))]=k
    r0=p.runs[0]; assert r0.text.startswith(m.group(0)); r0.text=f'Sơ đồ 2.{k}. '+r0.text[len(m.group(0)):]
for p in pars:
    if p.style.name.lower().startswith('toc') or p.style.name=='DanhMucSoDo': continue
    for r in p.runs:
        if re.search(r'Sơ đồ 2\.\d+',r.text):
            r.text=re.sub(r'Sơ đồ 2\.(\d+)',lambda m:f'Sơ đồ 2.{mp.get(int(m.group(1)),int(m.group(1)))}',r.text)
print('danh so lai',len(caps),'so do; doi so:',{a:b for a,b in mp.items() if a!=b})
# 3. vien den manh cho moi anh (tru logo bia)
start=[p for p in pars if p.style.name=='Heading 1' and p.text.strip()=='MỞ ĐẦU'][0]._p
n=0; seen=False
for el in body.iterchildren():
    if el is start: seen=True
    if not seen: continue
    for pic in el.iter('{%s}pic'%PIC):
        spPr=pic.find('{%s}spPr'%PIC)
        for old in spPr.findall('{%s}ln'%A): spPr.remove(old)
        ln=OxmlElement('a:ln'); ln.set('w','6350')
        sf=OxmlElement('a:solidFill'); c=OxmlElement('a:srgbClr'); c.set('val','000000'); sf.append(c); ln.append(sf)
        # a:ln phai dung sau prstGeom/xfrm
        spPr.append(ln); n+=1
print('them vien',n,'anh')
d.save(sys.argv[2])
