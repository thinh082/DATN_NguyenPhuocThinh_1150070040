import _diagrams_update as d
from _diagrams_update import *
page('00','Hinh_2_01_PhanRaChucNang')
for ix, labels in [(3,['Chọn chặng và tính giá theo vùng','Hủy vé và yêu cầu hoàn tiền']),(6,['Xử lý yêu cầu hoàn tiền'])]:
 x,y,w,h=rect(f'bfd_l2_{ix}_0')
 last=3 if ix==3 else 2
 _,y,_,_=rect(f'bfd_l2_{ix}_{last}')
 spine=cell(f'bfd_spine_{ix}').find('mxGeometry')
 sx=float(spine.find("mxPoint[@as='targetPoint']").get('x'))
 for j,label in enumerate(labels):
  ny=y+58*(j+1)
  box(f'new{ix}{j}',label,x,ny,w,48,'rounded=1;fillColor=#e8f0fa;')
  edge(f'arm{ix}{j}',style='endArrow=none;',points=[(sx,ny+24),(x,ny+24)])
 spine.find("mxPoint[@as='targetPoint']").set('y',str(ny+24))
page('01','Hinh_2_01_UseCase_TongQuat')
geom('uc_sys').set('height','1080')
geom('uc_rep').set('x','632')
for i,label,x,y,w,actor in [
 ('choose','Chọn tuyến, chặng và mua vé',250,730,265,'a_hk'),
 ('cancel','Hủy vé và yêu cầu hoàn tiền',250,865,265,'a_hk'),
 ('rate','Cấu hình tỷ lệ hoàn',710,925,250,'a_ad'),
 ('approve','Xử lý yêu cầu hoàn tiền',710,1010,250,'a_ad')]:
 box(i,label,x,y,w, sixty:=60,'ellipse;fillColor=#e8f0fa;')
 edge(i+'a',actor,i,style='edgeStyle=orthogonalEdgeStyle;endArrow=none;')
edge('chooseBuy','choose','uc_buy','«include»','edgeStyle=orthogonalEdgeStyle;dashed=1;endArrow=open;exitX=1;exitY=0.5;entryX=0.36;entryY=1;')
page('04','Hinh_2_04_Activity_MuaVe_KySo')
for c in d.root:
 g=c.find('mxGeometry')
 if g is None:continue
 if c.get('vertex')=='1' and c.get('parent') in ('sw3_u','sw3_s') and float(g.get('y','0'))>=120:
  g.set('y',str(float(g.get('y'))+143))
 if c.get('edge')=='1':
  for point in g.findall('.//mxPoint'):
   if point.get('y') and float(point.get('y'))>=120:point.set('y',str(float(point.get('y'))+143))
for i in ('sw3_u','sw3_s'):geom(i).set('height','883')
cell('a3_1').set('value','Chọn tuyến hoặc quét QR dán xe')
cell('a3_2').set('value','Kiểm tra biểu giá và diện ưu tiên')
cell('a3_3').set('value','Tạo đơn · Máy chủ tính lại giá và lưu chặng')
for i in ('a3_1','a3_2','a3_3'): print(i,rect(i),cell(i).get('parent'))
# Place the optional quote in a compact pair of activities immediately before the existing server checks.
for i in ('a3_1','a3_2','a3_3','a3_st'):
 print(i,E.tostring(cell(i),encoding='unicode')[:700])
x1,y1,w1,h1=rect('a3_1')
x2,y2,w2,h2=rect('a3_2')
box('pick','Nếu có giá vùng, chọn chiều và điểm lên/xuống',x1,y1+h1+15,w1,58,'rounded=1;',parent='sw3_u')
box('quote','GET gia-chang · Trả giá tạm tính',x2,y2-70,w2,48,'rounded=1;',parent='sw3_s')
cell('e3_2').set('target','pick')
edge('pickQuote','pick','quote',style='edgeStyle=orthogonalEdgeStyle;endArrow=block;')
edge('quoteContinue','quote','a3_2',style='endArrow=block;')
page('14','Hinh_2_13_Seq_MuaVe_KySo')
for c in d.root:
 i=c.get('id'); g=c.find('mxGeometry')
 if g is None:continue
 if i.startswith('s9_'):g.set('height',str(float(g.get('height'))+120))
 if i.startswith('f9_') and g.get('y'):g.set('y',str(float(g.get('y'))+120))
 for point in g.findall('.//mxPoint'):
  if point.get('y') and float(point.get('y'))>=180:point.set('y',str(float(point.get('y'))+120))
cell('m9_1').set('value','Chọn tuyến / Quét QR dán xe')
cell('m9_3').set('value','Tính lại giá, lưu đơn và chặng')
def msg(i,t,x1,x2,y,dash=False):
 edge(i,label=t,style='verticalAlign=bottom;endArrow=block;'+('dashed=1;' if dash else ''),points=[(x1,y),(x2,y)])
msg('sel','Chọn chiều, điểm lên và xuống',90,309,177)
msg('get','GET /api/Ve/gia-chang',319,585,220)
msg('return','Trả giá chặng tạm tính',585,319,263,True)
box('optQuote','opt [Biểu giá có giá vùng]',230,148,403,23,'strokeColor=none;align=left;fontStyle=1;')
def step(i,t,y,x=10,w=465,h=42,style='rounded=1;'):
 box(i,t,x,y,w,h,style+'fillColor=#edf3fa;')
def flow(s,t,l=''):
 edge(s+t,s,t,l,'edgeStyle=orthogonalEdgeStyle;endArrow=block;')
page('33_Activity_HuyVe_HoanTien','Hinh_Activity_HuyVe_HoanTien',True)
step('a','Hành khách chọn vé trong Ví vé',10,115,390)
step('b','Vé của hành khách đang hoạt động và còn hạn?\nChưa có lượt đi hợp lệ, chưa đủ 15 phút?\nCó tỷ lệ hoàn và thực trả > 0?',78,115,390,80,'rounded=0;')
step('no','Báo lý do',96,535,125,44)
step('c','Nhập ngân hàng, số tài khoản, tên chủ tài khoản,\nsố điện thoại và lý do (tùy chọn)',190,115,390,55)
step('d','Hành khách xác nhận hủy vé',270,115,390)
step('e','API kiểm tra lại · Thu hồi vé, ghi nhật ký\nvà tạo yêu cầu ChoHoanTien',337,115,390,58)
step('f','Quản trị viên xem chi tiết yêu cầu',420,115,390)
step('g','Chuyển khoản thủ công, nhập mã giao dịch\n→ DaHoanTien',500,0,300,64)
step('h','Nhập lý do từ chối → TuChoi\nVé vẫn bị thu hồi',500,325,300,64)
for a,b,l in [('a','b',''),('b','no','Không'),('b','c','Có'),('c','d',''),('d','e',''),('e','f',''),('f','g','Đã chuyển khoản'),('f','h','Từ chối')]:flow(a,b,l)
page('34_Seq_HuyVe_HoanTien','Hinh_Seq_HuyVe_HoanTien',True)
xs=[70,410,670,1030]
for i,(x,t) in enumerate(zip(xs,['App hành khách','API SmartBus','SQL Server','Web Admin'])):
 box('p'+str(i),t,x-65,0,130,42,'fillColor=#edf3fa;fontStyle=1;')
 edge('life'+str(i),style='endArrow=none;dashed=1;',points=[(x,42),(x,715)])
messages=[
 (0,1,'GET /api/Ve/dieu-kien-huy',0),
 (1,2,'Tra vé của khách và lượt đi hợp lệ',0),
 (1,0,'Điều kiện, hạn hủy và tiền hoàn',1),
 (0,1,'POST /api/Ve/huy-ve',0),
 (1,2,'Bắt đầu giao dịch serializable',0),
 (1,2,'Kiểm tra lại · Mã hóa STK AES-256-GCM',0),
 (1,2,'Thu hồi vé, ghi NhatKyThuHoiVe',0),
 (1,2,'Tạo YeuCauHuyVe · Commit',0),
 (1,0,'ChoHoanTien',1),
 (0,1,'GET /api/Ve/yeu-cau-hoan-tien-cua-toi',0),
 (1,0,'Lịch sử, số tài khoản đã che',1),
 (3,1,'GET /api/Admin/yeu-cau-hoan-tien',0),
 (1,3,'Danh sách · Số tài khoản đã che',1),
 (3,1,'GET /api/Admin/yeu-cau-hoan-tien/{id}',0),
 (1,3,'Chi tiết · Chỉ giải mã khi đang chờ',1),
 (3,1,'POST /api/Admin/yeu-cau-hoan-tien/{id}/da-hoan\nhoặc POST /api/Admin/yeu-cau-hoan-tien/{id}/tu-choi',0),
 (1,2,'Cập nhật có điều kiện',0),
 (1,3,'DaHoanTien hoặc TuChoi',1)]
for i,(a,b,t,k) in enumerate(messages):
 msg('m'+str(i),t,xs[a],xs[b],76+i*35+(14 if i>=15 else 0),k)
page('35_LuuDo_TinhGiaTheoVung','LuuDo_05_TinhGiaTheoVung',True)
steps=[
 ('a','Nhận giaVeId, loTrinhId, tuThuTu, denThuTu',52),
 ('b','Kiểm tra biểu giá vé lượt đang hoạt động và có tuyến.\nLộ trình thuộc tuyến, còn hiệu lực, có đủ hai mốc.\nĐiểm lên phải có thứ tự nhỏ hơn điểm xuống.',76),
 ('c','Đọc N mức giá và hai vùng đã lưu.\nKiểm tra N ≥ 2 và giá cao nhất khớp biểu giá.',58),
 ('d','Bậc = vùng xuống − vùng lên + 1.\nKiểm tra vùng hợp lệ và có mức giá ứng với bậc.',58),
 ('e','Giá gốc chặng = mức giá ứng với bậc.',44),
 ('f','Áp tỷ lệ miễn giảm của biểu giá toàn tuyến.\nLàm tròn tiền giảm đến đồng, tối đa bằng giá gốc.',58),
 ('g','Thực thu = giá gốc chặng − tiền miễn giảm.',44)]
y=10
for i,(k,t,h) in enumerate(steps):
 step(k,t,y,10,475,h)
 if i:flow(steps[i-1][0],k)
 y+=h+25
step('err','Báo dữ liệu\nkhông hợp lệ',168,540,130,60)
for a in 'bcd':flow(a,'err')
tree.write(src,encoding='UTF-8',xml_declaration=True)
Mapfile=base/'tools/export_drawio.py'
s=Mapfile.read_text(encoding='utf8')
for n,f in mapping.items():
 if f"'{n}':" not in s:s=s.replace('MAP = {',f"MAP = {{\n    '{n}': '{f}',",1)
Mapfile.write_text(s,encoding='utf8')
tool=r'C:/Program Files/draw.io/draw.io.exe'
for i,p in enumerate(tree.getroot(),1):
 n=p.get('name')
 if n not in mapping:continue
 out=base/'diagrams'/(mapping[n]+'.png')
 temp=out.with_suffix('.render.png')
 subprocess.run([tool,'--export','--format','png','--scale','3','--border','12','--page-index',str(i),'--output',str(temp.resolve()),str(src.resolve())],check=True)
 with Image.open(temp) as im:
  print(n,im.size,flush=True)
  im.save(out,dpi=(300,300))
 temp.unlink()

