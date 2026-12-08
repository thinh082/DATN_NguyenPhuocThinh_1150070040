from docx import Document
from pathlib import Path
import re,xml.etree.ElementTree as E
p=next(Path('word/NopBai_DATN_1150070040').glob('Nguyen*BaoCaoDATN.docx'))
d=Document(p)
for i,x in enumerate(d.paragraphs):
 if i>40 and (x.style.name.startswith(('Heading','DanhMuc')) or re.search(r'cao nhất|chặng|đề xuất|Sơ đồ 2\.|Bảng 2\.|^\[\d+\]|Ngoài ra, phiên bản',x.text,re.I)):
  print(i,x.style.name,x.text[:480])
for i,t in enumerate(d.tables):
 print('T',i,len(t.rows),' / '.join(c.text[:100] for c in t.rows[0].cells))
root=E.parse('word/SmartBus - So do UML va ERD.drawio')
for p in root.getroot():
 if p.get('name','').startswith(('00','01','04','14','10a','10b','11a','11b')):
  print(p.get('name'))
  print([(c.get('id'),c.get('value'),c.get('source'),c.get('target')) for c in p.findall('.//mxCell') if c.get('value') or c.get('edge')][:150])

