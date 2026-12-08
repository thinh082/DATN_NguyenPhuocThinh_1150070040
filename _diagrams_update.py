from pathlib import Path
import xml.etree.ElementTree as E
from shutil import copy2
import re, subprocess
from PIL import Image
base=Path('word')
src=base/'SmartBus - So do UML va ERD.drawio'
bak=src.with_name(src.stem+'.backup_truoc_gia_vung_huy_ve_2026-12-08.drawio')
if not bak.exists(): copy2(src,bak)
tree=E.parse(bak)
pages={p.get('name'):p for p in tree.getroot()}
mapping={}
font='fontFamily=Times New Roman;fontSize=17.3;fontColor=#000000;'
def page(prefix,file,new=False):
 global root
 name=next((n for n in pages if n.startswith(prefix+'_')),prefix)
 if new:
  p=E.SubElement(tree.getroot(),'diagram',id=prefix,name=prefix)
  root=E.SubElement(E.SubElement(p,'mxGraphModel',page='0'),'root')
  E.SubElement(root,'mxCell',id='0')
  E.SubElement(root,'mxCell',id='1',parent='0')
 else:
  root=pages[name].find('.//root')
 mapping[name]=file
def cell(i): return next(c for c in root if c.get('id')==i)
def geom(i): return cell(i).find('mxGeometry')
def box(i,t,x,y,w,h,style='',parent='1'):
 c=E.SubElement(root,'mxCell',id=i,value=t,parent=parent,vertex='1',style='whiteSpace=wrap;html=1;strokeColor=#324863;fillColor=#ffffff;'+font+style)
 return E.SubElement(c,'mxGeometry',x=str(x),y=str(y),width=str(w),height=str(h),attrib={'as':'geometry'})
def edge(i,s=None,t=None,label='',style='',points=None):
 a=dict(id=i,value=label,parent='1',edge='1',style='html=1;strokeColor=#324863;labelBackgroundColor=#ffffff;'+font+style)
 if s:a['source']=s
 if t:a['target']=t
 g=E.SubElement(E.SubElement(root,'mxCell',a),'mxGeometry',relative='1',attrib={'as':'geometry'})
 if points:
  for n,(x,y) in zip(('sourcePoint','targetPoint'),points):E.SubElement(g,'mxPoint',x=str(x),y=str(y),attrib={'as':n})
 return g
def rect(i): return tuple(float(geom(i).get(k,'0')) for k in ('x','y','width','height'))
def entity(i,title,rows,x,y,w=270):
 h=34+len(rows)*22
 box(i,'<b>'+title+'</b>',x,y,w,34,'fillColor=#e8f0fa;')
 box(i+'body','<br/>'.join(rows),x,y+34,w,h-34,'align=left;verticalAlign=top;spacingLeft=8;spacingTop=2;')
 return i+'body'
def outer():
 return [(c.get('id'),rect(c.get('id'))) for c in root if c.get('vertex')=='1' and c.get('parent')=='1' and c.find('mxGeometry') is not None]
def link(i,s,t,left,right,side='left',sy=.5,ty=.5,track=None):
 sx,y,w,h=rect(s); tx,z,tw,th=rect(t)
 x = sx if side=='left' else sx+w
 end = tx if side=='left' else tx+tw
 g=edge(i,s,t,style=f'endArrow=none;exitX={0 if side=="left" else 1};exitY={sy};entryX={0 if side=="left" else 1};entryY={ty};')
 ar=E.SubElement(g,'Array',attrib={'as':'points'})
 for yy in (y+h*sy,z+th*ty):E.SubElement(ar,'mxPoint',x=str(track),y=str(yy))
 for j,(xx,yy,v) in enumerate(((x,y+h*sy,left),(end,z+th*ty,right))):
  box(i+str(j),v,xx-45 if side=='left' else xx+4,yy-23,41,22,'strokeColor=none;')
refund=['id','veId','nguoiDungId','donHangId','lyDo','soTienVe','phanTramHoan','soTienHoan','nganHang','tenChuTaiKhoan','sdtLienHe','soTaiKhoanMaHoa','soTaiKhoanCuoi','trangThai','taoLuc','xuLyLuc','nguoiXuLyId','maGiaoDichHoan','ghiChuXuLy']
for prefix,file,erd in [('11a','Hinh_ERD_1_NguoiDung_DonHang_Ve',True),('10a','Hinh_Class_1_NguoiDung_DonHang_Ve',False)]:
 page(prefix,file)
 o=outer(); bottom=max(y+h for i,(x,y,w,h) in o)
 if erd:
  ids=[next(c.get('id') for c in root if c.get('value')==n) for n in ('NguoiDung','DonHang','Ve')]
  rows=[{'id':'PK  ','veId':'FK, UNIQUE  ','nguoiDungId':'FK  ','donHangId':'FK  ','nguoiXuLyId':'FK, NULL  '}.get(n,'')+n for n in refund]
 else:
  ids=['clsA_c1','clsA_c7','clsA_c10']
  types='long long int long string? decimal decimal decimal string string string byte[] string string DateTime DateTime? int? string? string?'.split()
  rows=[f'+{n}: {t}' for n,t in zip(refund,types)]
  rows+=['<b>Nghiệp vụ qua service / API</b>','huyVe() · DaHoanTien() · TuChoi()']
 target=entity('refund','YeuCauHuyVe',rows,20,bottom+40,315)
 # Route each association in the margin on its source side, then around the bottom.
 minx=min(x for i,(x,y,w,h) in o)
 maxx=max(x+w for i,(x,y,w,h) in o)
 tx,ty,tw,th=rect(target)
 for j,(s,l,r) in enumerate([(ids[0],'1','0..*'),(ids[1],'1','0..*'),(ids[2],'1','0..1'),(ids[0],'0..1','0..*')]):
  x,y,w,h=rect(s); right=x>minx+30; sy=.32 if j==0 else .7 if j==3 else .5
  track=maxx+55+j*22 if right else minx-65-j*22
  yy=ty+30+j*48
  g=edge('refundE'+str(j),s,target,style=f'endArrow=none;exitX={int(right)};exitY={sy};entryX={int(right)};entryY={(yy-ty)/th};')
  ar=E.SubElement(g,'Array',attrib={'as':'points'})
  for xx,py in [(track,y+h*sy),(track,yy)]:E.SubElement(ar,'mxPoint',x=str(xx),y=str(py))
  for k,(xx,py,v) in enumerate(((x+w+5 if right else x-43,y+h*sy,l),(tx+tw+5 if right else tx-43,yy,r))):
   box(f'refundL{j}{k}',v,xx,py-23,42,22,'strokeColor=none;')
  if j in (0,3):
   box(f'role{j}','Người yêu cầu' if j==0 else 'Người xử lý',track-115,yy-22,112,22,'strokeColor=none;align=right;')
for prefix,file,erd in [('11b','Hinh_ERD_2_VanHanh_SoatVe',True),('10b','Hinh_Class_2_VanHanh_SoatVe',False)]:
 page(prefix,file)
 o=outer(); bottom=max(y+h for i,(x,y,w,h) in o)
 if erd:
  route='erdB_t1'; itinerary='erdB_t17'
  price=['PK  id','FK  tuyenXeId','bac','giaGoc','canCuChinhSach','UNIQUE (tuyenXeId, bac)']
  marks=['PK  id','FK  loTrinhId','thuTu','tenDiem','vung','UNIQUE (loTrinhId, thuTu)']
 else:
  route='clsB_c1'
  itinerary=entity('itinerary','LoTrinh',['+id: int','+tuyenXeId: int','+chieu: string','+phienBan: int'],20,bottom+40)
  link('routeIt',route,itinerary,'1','0..*',track=-100,sy=.22)
  price=['+id: int','+tuyenXeId: int','+bac: byte','+giaGoc: decimal','+canCuChinhSach: string?']
  marks=['+id: int','+loTrinhId: int','+thuTu: short','+tenDiem: string','+vung: byte']
  bottom+=155
 m=entity('marks','MocLoTrinh',marks,20,bottom+40)
 p=entity('price','MucGiaChang',price,20,bottom+225)
 link('itMarks',itinerary,m,'1','0..*',track=-48,sy=.65)
 link('routePrice',route,p,'1','0..*',track=-142,sy=.8)
 if not erd:
  service=entity('fareService','VeService',['+layMocChang(tuyenXeId)','+tinhGiaChang(giaVeId,','  loTrinhId, tuThuTu, denThuTu)','Bậc = vùng xuống − vùng lên + 1','Giảm theo tỷ lệ biểu giá toàn tuyến'],365,bottom+130,275)
  edge('usesMarks',service,m,'', 'dashed=1;endArrow=open;edgeStyle=orthogonalEdgeStyle;')
  edge('usesPrice',service,p,'', 'dashed=1;endArrow=open;edgeStyle=orthogonalEdgeStyle;')
page('00','Hinh_2_01_PhanRaChucNang')
for i in ('bfd_l2_3_0','bfd_l2_3_1','bfd_l2_3_2','bfd_l2_3_3'):
 print(i,rect(i))
print('00',outer()[:8])
page('01','Hinh_2_01_UseCase_TongQuat')
print('01',outer())
page('04','Hinh_2_04_Activity_MuaVe_KySo')
print('04',outer())
page('14','Hinh_2_13_Seq_MuaVe_KySo')
print('14',outer())
for i in ('s9_a','s9_b','s9_c','s9_e','m9_1','m9_2'): print(E.tostring(cell(i),encoding='unicode')[:1200])

