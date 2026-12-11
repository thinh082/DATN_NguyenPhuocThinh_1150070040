import re, struct, subprocess, zlib, os

ROOT = r'E:/Project/DATN_NguyenPhuocThinh_1150070040/word/'
SRC = ROOT + 'SmartBus - So do UML va ERD.drawio'
EXE = r'C:/Program Files/draw.io/draw.io.exe'
MAP = {
    '11a_ERD_NguoiDung_DinhDanh': 'Hinh_ERD_1_NguoiDung_DinhDanh',
    '11b_ERD_DonHang_ThanhToan_Ve': 'Hinh_ERD_2_DonHang_ThanhToan_Ve',
    '11c_ERD_MangLuoi_GiaVung': 'Hinh_ERD_3_MangLuoi_GiaVung',
    '11d_ERD_SoatVe_DongBo': 'Hinh_ERD_4_SoatVe_DongBo',
    '10a_Class_NguoiDung_DinhDanh': 'Hinh_Class_1_NguoiDung_DinhDanh',
    '10b_Class_DonHang_ThanhToan_Ve': 'Hinh_Class_2_DonHang_ThanhToan_Ve',
    '10c_Class_MangLuoi_GiaVung': 'Hinh_Class_3_MangLuoi_GiaVung',
    '10d_Class_SoatVe_DongBo': 'Hinh_Class_4_SoatVe_DongBo',
    '36_Activity_ThanhToan_VNPAY': 'Hinh_Activity_ThanhToan_VNPAY',
    '37_Seq_ThanhToan_VNPAY': 'Hinh_Seq_ThanhToan_VNPAY',
    '35_LuuDo_TinhGiaTheoVung': 'LuuDo_05_TinhGiaTheoVung',
    '34_Seq_HuyVe_HoanTien': 'Hinh_Seq_HuyVe_HoanTien',
    '33_Activity_HuyVe_HoanTien': 'Hinh_Activity_HuyVe_HoanTien',
    '10b_Class_VanHanh_SoatVe': 'Hinh_Class_2_VanHanh_SoatVe',
    '11b_ERD_VanHanh_SoatVe': 'Hinh_ERD_2_VanHanh_SoatVe',
    '10a_Class_NguoiDung_DonHang_Ve': 'Hinh_Class_1_NguoiDung_DonHang_Ve',
    '11a_ERD_NguoiDung_DonHang_Ve': 'Hinh_ERD_1_NguoiDung_DonHang_Ve',
    '00_PhanRaChucNang': 'Hinh_2_01_PhanRaChucNang',
    '01_UseCase_TongQuat': 'Hinh_2_01_UseCase_TongQuat',
    '02_Activity_DangNhap': 'Hinh_2_02_Activity_DangNhap',
    '03_Activity_HoSoUuTien': 'Hinh_2_03_Activity_HoSoUuTien',
    '04_Activity_MuaVe_KySo': 'Hinh_2_04_Activity_MuaVe_KySo',
    '05_Activity_SoatVe_Offline': 'Hinh_2_05_Activity_SoatVe_Offline',
    '06_Activity_DongBo_QuetTrung': 'Hinh_2_06_Activity_DongBo_QuetTrung',
    '07_Activity_TraCuuCCCD_KhoaVe': 'Hinh_2_07_Activity_TraCuuCCCD_KhoaVe',
    '08_Activity_QuanTri_CanhBao': 'Hinh_2_08_Activity_QuanTri_CanhBao',
    '09_Deployment_KienTruc': 'Hinh_2_09_Deployment_KienTruc',
    '12_Seq_DangNhap': 'Hinh_2_11_Seq_DangNhap',
    '13_Seq_HoSoUuTien': 'Hinh_2_12_Seq_HoSoUuTien',
    '14_Seq_MuaVe_KySo': 'Hinh_2_13_Seq_MuaVe_KySo',
    '15_Seq_SoatVe_Offline': 'Hinh_2_14_Seq_SoatVe_Offline',
    '16_Seq_DongBo_QuetTrung': 'Hinh_2_15_Seq_DongBo_QuetTrung',
    '17_Seq_TraCuuCCCD_KhoaVe': 'Hinh_2_16_Seq_TraCuuCCCD_KhoaVe',
    '18_Seq_QuanTri_CanhBao': 'Hinh_2_17_Seq_QuanTri_CanhBao',
    '19_LuuDo_SinhQRDong': 'LuuDo_01_SinhQRDong',
    '20_LuuDo_QuetQROffline': 'LuuDo_02_QuetQROffline',
    '21_LuuDo_DongBoQuetTrung': 'LuuDo_03_DongBoQuetTrung',
    '22_LuuDo_QuetQRDanhXe': 'LuuDo_04_QuetQRDanhXe',
    '23_UI_DangNhap': 'Wireframe_01_DangNhap',
    '24_UI_LuuHoSo': 'Wireframe_02_LuuHoSo',
    '25_UI_HienQRVe': 'Wireframe_03_HienQRVe',
    '26_UI_TraCuuTuyen': 'Wireframe_04_TraCuuTuyen',
    '27_UI_SoatVe': 'Wireframe_05_SoatVe',
    '30_Seq_XacThucDinhDanh_CapThe': 'Hinh_Seq_XacThucDinhDanh_CapThe',
    '31_Seq_TheMienPhi_SoatVe': 'Hinh_Seq_TheMienPhi_SoatVe',
    '32_LuuDo_ViVeQR_MienPhi_TinhPhi': 'Hinh_LuuDo_ViVeQR_MienPhi_TinhPhi',
}


def set_dpi(path, dpi=300):
    b = open(path, 'rb').read()
    ppm = round(dpi / 0.0254)
    data = struct.pack('>IIB', ppm, ppm, 1)
    chunk = struct.pack('>I', 9) + b'pHYs' + data + struct.pack('>I', zlib.crc32(b'pHYs' + data) & 0xffffffff)
    out = b[:8]
    i = 8
    inserted = False
    while i < len(b):
        ln = struct.unpack('>I', b[i:i + 4])[0]
        typ = b[i + 4:i + 8]
        end = i + 12 + ln
        if typ == b'pHYs':
            i = end
            continue
        if typ == b'IDAT' and not inserted:
            out += chunk
            inserted = True
        out += b[i:end]
        i = end
    open(path, 'wb').write(out)


names = re.findall(r'<diagram [^>]*name="([^"]+)"', open(SRC, encoding='utf8').read())
for idx, name in enumerate(names, start=1):
    if name not in MAP:
        continue
    out = ROOT + 'diagrams/' + MAP[name] + '.png'
    subprocess.run([EXE, '--export', '--format', 'png', '--scale', '3', '--page-index', str(idx), '--output', out, SRC],
                   check=True, capture_output=True)
    set_dpi(out)
    w, h = struct.unpack('>II', open(out, 'rb').read()[16:24])
    print(f'{idx:>2} {name:<34} -> {MAP[name]}.png {w}x{h}')
