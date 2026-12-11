import docx,sys,re,copy
from docx.oxml.ns import qn
from docx.table import _Row
from docx.text.paragraph import Paragraph
d=docx.Document(sys.argv[1])
ab=next(t for t in d.tables if t.rows[0].cells[0].text.strip()=='Từ viết tắt')
NEW={'ACID':'Tính nguyên tố, nhất quán, cô lập và bền vững của giao dịch','AF':'Luồng thay thế (Alternative Flow)','BR':'Quy tắc nghiệp vụ (Business Rule)',
'CSV':'Tệp dữ liệu phân tách bằng dấu phẩy','EF':'Luồng ngoại lệ (Exception Flow)','FIPS':'Tiêu chuẩn xử lý thông tin liên bang Hoa Kỳ','FK':'Khóa ngoại',
'KPI':'Chỉ số đo lường hiệu quả','NĐ-CP':'Nghị định Chính phủ','NFR':'Yêu cầu phi chức năng (Non-Functional Requirement)','NIST':'Viện Tiêu chuẩn và Công nghệ Quốc gia Hoa Kỳ',
'OTP':'Mật khẩu dùng một lần','PDF':'Định dạng tài liệu di động','PEM':'Định dạng văn bản lưu khóa mật mã','PK':'Khóa chính','POS':'Thiết bị bán hàng tại điểm',
'RSA':'Thuật toán mật mã khóa công khai Rivest–Shamir–Adleman','SDK':'Bộ công cụ phát triển phần mềm','SQL':'Ngôn ngữ truy vấn có cấu trúc','TC':'Trường hợp kiểm thử (Test Case)',
'TP.HCM':'Thành phố Hồ Chí Minh','TT-BGTVT':'Thông tư Bộ Giao thông vận tải','UC':'Ca sử dụng (Use Case)','UQ':'Ràng buộc duy nhất (Unique)','URL':'Địa chỉ tài nguyên trên Internet',
'UTC':'Giờ phối hợp quốc tế','VNPAY':'Cổng thanh toán điện tử VNPAY'}
rows={r.cells[0].text.strip():r.cells[1].text.strip() for r in ab.rows[1:]}
for k,v in NEW.items(): rows.setdefault(k,v)
order='AĂÂBCDĐEÊFGHIJKLMNOÔƠPQRSTUƯVWXYZ'
key=lambda s:[order.index(c) if c in order else 100+ord(c) for c in s.upper()]
items=sorted(rows.items(),key=lambda kv:key(kv[0]))
tpl=copy.deepcopy(ab.rows[1]._tr)
for r in list(ab.rows[1:]): r._tr.getparent().remove(r._tr)
for k,v in items:
    tr=copy.deepcopy(tpl); ab._tbl.append(tr); r=_Row(tr,ab)
    for c,t in zip(r.cells,(k,v)):
        p=c.paragraphs[0]; p.runs[0].text=t
        for x in p.runs[1:]: x._r.getparent().remove(x._r)
print('tu viet tat:',len(items))
d.save(sys.argv[2])
# ---- ra soat thu tu ----
pars=[Paragraph(e,d) for e in d.element.body.iter(qn('w:p'))]
print('== Heading')
last={}
for p in pars:
    s=p.style.name
    if s in('Heading 2','Heading 3'):
        m=re.match(r'(\d+)\.(\d+)\.(?:(\d+)\.)? ',p.text)
        if not m: print('  khong so:',p.text); continue
        print('  ',p.text[:60]) if False else None
seq=[re.match(r'(\d+(?:\.\d+)+)\.',p.text).group(1) for p in pars if p.style.name in('Heading 2','Heading 3') and re.match(r'\d',p.text)]
prev=None
for s in seq:
    parts=list(map(int,s.split('.')))
    if prev:
        ok=(len(parts)==3 and ((len(prev)==2 and parts[:2]==prev and parts[2]==1) or (len(prev)==3 and parts[:2]==prev[:2] and parts[2]==prev[2]+1))) or \
           (len(parts)==2 and ((parts[0]==prev[0] and parts[1]==prev[1]+1) or (parts[0]==prev[0]+1 and parts[1]==1)))
        if not ok: print('  nhay so:','.'.join(map(str,prev)),'->',s)
    prev=parts
print('  so muc:',len(seq))
print('== Chu thich')
for style,pre in (('DanhMucSoDo','Sơ đồ'),('DanhMucHinh','Hình'),('DanhMucBang','Bảng')):
    nums=[tuple(map(int,re.match(pre+r' (\d+)\.(\d+)',p.text).groups())) for p in pars if p.style.name==style and re.match(pre+r' \d',p.text)]
    bad=[(a,b) for a,b in zip(nums,nums[1:]) if not ((b[0]==a[0] and b[1]==a[1]+1) or (b[0]>a[0] and b[1]==1))]
    if nums and nums[0][1]!=1: bad.insert(0,('dau',nums[0]))
    print(f'  {pre}: {len(nums)} muc, loi thu tu: {bad}')
    sty_wrong=[p.text[:40] for p in pars if re.match(pre+r' \d+\.\d+[.:] ',p.text) and p.style.name!=style and not p.style.name.lower().startswith('toc') and len(p.text)<200]
    if sty_wrong: print('   sai style:',sty_wrong)
print('== Trich dan')
head=[i for i,p in enumerate(pars) if p.text.strip()=='TÀI LIỆU THAM KHẢO' and not p.style.name.startswith('toc')][-1]
first=[]
for p in pars[:head]:
    if p.style.name.lower().startswith('toc'): continue
    for m in re.findall(r'\[(\d+)\]',p.text):
        if int(m) not in first: first.append(int(m))
print('  thu tu xuat hien:',first)
refs=[int(re.match(r'\[(\d+)\]',p.text).group(1)) for p in pars[head+1:] if re.match(r'\[\d+\]\t',p.text)]
print('  danh sach:',refs)
