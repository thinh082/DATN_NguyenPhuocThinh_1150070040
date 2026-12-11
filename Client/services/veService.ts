import apiClient, { PhanHoiApi } from './api';

export interface BieuGia {
  phanTramHoan?: number | null;
  id: number;
  maLoaiVe: string;
  tenLoaiVe: string;
  nhomDoiTuongId: number;
  tenNhomDoiTuong: string;
  tuyenXeId: number | null;
  tenTuyen: string;
  maTuyen?: string | null;
  giaGoc: number;
  soTienMienGiam: number;
  giaThucThu: number;
  coGiaChang?: boolean;
  giaChangThapNhat?: number | null;
}

export interface GiaChang {
  giaVeId: number;
  loTrinhId: number;
  tuThuTu: number;
  denThuTu: number;
  tenTramLen: string;
  tenTramXuong: string;
  vungLen: number;
  vungXuong: number;
  soVungDiQua: number;
  soMucGia: number;
  giaGoc: number;
  soTienMienGiam: number;
  giaThucThu: number;
  canCuChinhSach?: string | null;
}

export interface ChangDaChon { loTrinhId: number; tuThuTu: number; denThuTu: number; tenTramLen: string; tenTramXuong: string }

export const MA_THE_MIEN_PHI = 'TheMienPhi';

export interface VeDienTu {
  coTheHuy?: boolean;
  id: number;
  maVe: string;
  maLoaiVe?: string;
  tenLoaiVe: string;
  tenNhomDoiTuong: string;
  tenTuyen: string;
  maTuyen: string;
  hieuLucTu: string;
  hetHanLuc: string;
  trangThai: string;
  maTotpHienTai: string;
  soGiayConLai: number;
  maQrPayload: string;
  biMatTotp: string;
  chuKyBase64: string;
  tenTramLen?: string | null;
  tenTramXuong?: string | null;
}

export interface LuotDi {
  id: number; maVe: string; maLoaiVe: string; trangThai: string; lyDoHuy: string | null;
  thoiDiemQuet: string; cheDo: string; phuongThuc: string; maTuyen: string; tenTuyen: string; bienSo: string;
}

export async function layLichSuLuotDi(): Promise<PhanHoiApi<LuotDi[]>> {
  return (await apiClient.get<PhanHoiApi<LuotDi[]>>('/api/Ve/lich-su-luot-di')).data;
}

export const layDanhSachBieuGia = async (tuyenXeId?: number, chiTinhPhi = false): Promise<PhanHoiApi<BieuGia[]>> => {
  const params = new URLSearchParams();
  if (tuyenXeId) params.set('tuyenXeId', String(tuyenXeId));
  if (chiTinhPhi) params.set('chiTinhPhi', 'true');
  const qs = params.toString();
  const url = qs ? `/api/Ve/danh-sach-bieu-gia?${qs}` : '/api/Ve/danh-sach-bieu-gia';
  const response = await apiClient.get<PhanHoiApi<BieuGia[]>>(url);
  return response.data;
};

export async function layTheMienPhi(): Promise<PhanHoiApi<VeDienTu>> {
  return (await apiClient.get<PhanHoiApi<VeDienTu>>('/api/Ve/the-mien-phi')).data;
}

export interface ChiTietGiaTuyen {
  tuyen: {
    maTuyen: string;
    tenTuyen: string;
    cuLyKm: number | null;
    gioBatDau: string;
    gioKetThuc: string;
  };
  loTrinhs: {
    id: number;
    chieu: string;
    tenLoTrinh: string;
    moc: { thuTu: number; tenDiem: string; vung: number }[];
  }[];
  mucGia: { bac: number; giaGoc: number }[];
}

export async function layMocChang(tuyenXeId: number): Promise<PhanHoiApi<ChiTietGiaTuyen>> {
  return (await apiClient.get<PhanHoiApi<ChiTietGiaTuyen>>('/api/Ve/moc-chang', { params: { tuyenXeId } })).data;
}

export async function tinhGiaChang(giaVeId: number, loTrinhId: number, tuThuTu: number, denThuTu: number): Promise<PhanHoiApi<GiaChang>> {
  const qs = new URLSearchParams({ giaVeId: String(giaVeId), loTrinhId: String(loTrinhId), tuThuTu: String(tuThuTu), denThuTu: String(denThuTu) });
  return (await apiClient.get<PhanHoiApi<GiaChang>>(`/api/Ve/gia-chang?${qs.toString()}`)).data;
}

export const taoDonHang = async (thongTin: {
  nguoiDungId: number;
  giaVeId: number;
  soLuong?: number;
  maYeuCau?: string;
  loTrinhId?: number;
  tuThuTu?: number;
  denThuTu?: number;
}): Promise<PhanHoiApi<any>> => {
  const response = await apiClient.post<PhanHoiApi<any>>('/api/Ve/tao-don-hang', thongTin);
  return response.data;
};

export interface ThanhToanGiaLapRequest {
  donHangId: number;
  requestId: string;
  ketQua: 'ThanhCong' | 'ThatBai' | 'Huy';
}

export const thanhToanGiaLap = async (thongTin: ThanhToanGiaLapRequest): Promise<PhanHoiApi<any>> => {
  const response = await apiClient.post<PhanHoiApi<any>>('/api/Ve/thanh-toan-gia-lap', thongTin);
  return response.data;
};

export async function taoUrlVnPay(donHangId: number): Promise<PhanHoiApi<{ url: string; maYeuCau: string; hetHanLuc: string }>> {
  return (await apiClient.post<PhanHoiApi<{ url: string; maYeuCau: string; hetHanLuc: string }>>('/api/ThanhToan/vnpay/tao-url', { donHangId })).data;
}

export async function layTrangThaiThanhToan(donHangId: number): Promise<PhanHoiApi<{ donHangId: number; trangThaiDonHang: string; trangThaiThanhToan: string | null }>> {
  return (await apiClient.get<PhanHoiApi<{ donHangId: number; trangThaiDonHang: string; trangThaiThanhToan: string | null }>>(`/api/ThanhToan/trang-thai?donHangId=${donHangId}`)).data;
}

export const thanhToanDonHang = async (thongTin: {
  donHangId: number;
  congThanhToan?: string;
}): Promise<PhanHoiApi<any>> => {
  const response = await apiClient.post<PhanHoiApi<any>>('/api/Ve/thanh-toan-don-hang', thongTin);
  return response.data;
};

export const layDanhSachVeCuaToi = async (nguoiDungId: number): Promise<PhanHoiApi<VeDienTu[]>> => {
  const response = await apiClient.get<PhanHoiApi<VeDienTu[]>>(`/api/Ve/vi-ve-cua-toi?nguoiDungId=${nguoiDungId}`);
  return response.data;
};

export const layChiTietQrDong = async (maVe: string): Promise<PhanHoiApi<VeDienTu>> => {
  const response = await apiClient.get<PhanHoiApi<VeDienTu>>(`/api/Ve/chi-tiet-qr-dong?maVe=${maVe}`);
  return response.data;
};

export interface DieuKienHuyVe {
  coTheHuy: boolean;
  lyDo: string | null;
  soTienVe: number;
  phanTramHoan: number | null;
  soTienHoan: number | null;
  hanHuyLuc: string;
}

export interface ThongTinHuyVe {
  nganHang: string;
  soTaiKhoan: string;
  tenChuTaiKhoan: string;
  sdtLienHe: string;
  lyDo: string;
}

export interface YeuCauHoanTien {
  id: number;
  trangThai: 'ChoHoanTien' | 'DaHoanTien' | 'TuChoi';
  soTienHoan: number;
  nganHang: string;
  soTaiKhoan: string;
  maGiaoDichHoan: string | null;
  ghiChuXuLy: string | null;
}

export async function layDieuKienHuyVe(maVe: string): Promise<DieuKienHuyVe> {
  const { data } = await apiClient.get<PhanHoiApi<DieuKienHuyVe>>('/api/Ve/dieu-kien-huy', { params: { maVe } });
  if (data.statusCode !== 200) throw new Error(data.message);
  return data.data;
}

export async function huyVe(maVe: string, thongTin: ThongTinHuyVe) {
  const { data } = await apiClient.post<PhanHoiApi>('/api/Ve/huy-ve', { maVe, ...thongTin });
  if (data.statusCode !== 200) throw new Error(data.message);
}

export async function layYeuCauHoanTien(): Promise<YeuCauHoanTien[]> {
  const { data } = await apiClient.get<PhanHoiApi<YeuCauHoanTien[]>>('/api/Ve/yeu-cau-hoan-tien-cua-toi');
  if (data.statusCode !== 200) throw new Error(data.message);
  return data.data;
}
