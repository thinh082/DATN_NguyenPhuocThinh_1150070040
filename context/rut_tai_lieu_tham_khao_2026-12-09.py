import docx,re,sys,copy
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
d=docx.Document(sys.argv[1])
pars=[Paragraph(e,d) for e in d.element.body.iter(qn('w:p'))]
head=[i for i,p in enumerate(pars) if p.text.strip()=='TÀI LIỆU THAM KHẢO' and not p.style.name.startswith('toc')][-1]
MAP={1:1,2:2,8:2,3:3,17:3,5:4,11:4,21:4,7:5,22:6,9:7,10:8,12:9,19:10,20:11,25:12}
DROP={4,6,13,14,15,16,18,23,24}
# bo [2] sau FIPS 186-5
for p in pars[:head]:
    for r in p.runs:
        if 'FIPS 186-5 [2]' in r.text: r.text=r.text.replace('FIPS 186-5 [2]','FIPS 186-5')
n=0
for p in pars[:head]:
    if p.style.name.startswith('toc'): continue
    for r in p.runs:
        def sub(m):
            global n; n+=1
            k=int(m.group(2))
            if k in DROP: return ''
            return m.group(1)+f'[@{MAP[k]}]'
        if not re.search(r'\[\d+\]', r.text): continue
        r.text=re.sub(r'(\s?)\[(\d+)\]',sub,r.text).replace('[@','[')
print('doi',n,'trich dan')
# kiem tra con so ngoai 1..12
left=[m for p in pars[:head] if not p.style.name.startswith('toc') for m in re.findall(r'\[(\d+)\]',p.text)]
assert all(1<=int(x)<=12 for x in left), left
print('so trich dan con lai',len(left),sorted(set(int(x) for x in left)))
# danh sach tai lieu
refs={}
for p in pars[head+1:]:
    m=re.match(r'\[(\d+)\]\t',p.text)
    if m: refs[int(m.group(1))]=p
assert len(refs)==25
inv={}
for old,new in MAP.items():
    if old in (1,3,7,8,9,10,11,12,19,20,22,25): inv[new]=old
els=[refs[k]._p for k in sorted(refs)]
anchor=els[0].getprevious()
for e in els: e.getparent().remove(e)
for new in range(12,0,-1):
    e=refs[inv[new]]._p
    anchor.addnext(e)
    p=Paragraph(e,d)
    r=p.runs[0]
    assert r.text.startswith(f'[{inv[new]}]'), r.text
    r.text=f'[{new}]'+r.text[len(f'[{inv[new]}]'):]
d.save(sys.argv[2])
print('\n'.join(f'[{k}] '+Paragraph(refs[inv[k]]._p,d).text[4:90] for k in range(1,13)))
