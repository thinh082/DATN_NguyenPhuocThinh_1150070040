using Microsoft.EntityFrameworkCore;
using Server.Data;

namespace Server.Services;

public interface IBaoCaoService
{
    Task<dynamic> thongKeLuotDiTheoTuyen(DateTime tuNgay, DateTime denNgay);
    Task<dynamic> thongKeTheoNhomDoiTuong(DateTime tuNgay, DateTime denNgay);
    Task<dynamic> thongKeDoanhThu(DateTime tuNgay, DateTime denNgay);
    Task<dynamic> thongKeVeMienPhi(DateTime tuNgay, DateTime denNgay, int? tuyenXeId);
}

public class BaoCaoService : IBaoCaoService
{
    private readonly SmartBusDbContext _context;

    public BaoCaoService(SmartBusDbContext context)
    {
        _context = context;
    }

    // T16.05 [Service] Thống kê lượt đi theo tuyến
    public async Task<dynamic> thongKeLuotDiTheoTuyen(DateTime tuNgay, DateTime denNgay)
    {
        var luotDis = await _context.LuotDis
            .AsNoTracking()
            .Where(x => x.trangThai == "HopLe" && x.congNhanLuc >= tuNgay && x.congNhanLuc <= denNgay)
            .Include(x => x.Ve)
                .ThenInclude(v => v.tuyenXe)
            .ToListAsync();

        var ketQua = luotDis
            .GroupBy(x => new
            {
                maTuyen = x.Ve.tuyenXe != null ? x.Ve.tuyenXe.maTuyen : "TOAN_MANG",
                tenTuyen = x.Ve.tuyenXe != null ? x.Ve.tuyenXe.tenTuyen : "Toàn mạng lưới"
            })
            .Select(g => new
            {
                g.Key.maTuyen,
                g.Key.tenTuyen,
                tongSoLuotDi = g.Count(),
                soLuotVeLuot = g.Count(x => x.maLoaiVe == "VeLuot"),
                soLuotVeThang = g.Count(x => x.maLoaiVe == "VeThang")
            })
            .ToList();

        return ketQua;
    }

    // T16.07 [Service] Thống kê theo nhóm đối tượng
    public async Task<dynamic> thongKeTheoNhomDoiTuong(DateTime tuNgay, DateTime denNgay)
    {
        var luotDis = await _context.LuotDis
            .AsNoTracking()
            .Where(x => x.trangThai == "HopLe" && x.congNhanLuc >= tuNgay && x.congNhanLuc <= denNgay)
            .Include(x => x.Ve)
                .ThenInclude(v => v.nhomDoiTuong)
            .ToListAsync();

        var ketQua = luotDis
            .GroupBy(x => new
            {
                x.Ve.nhomDoiTuongId,
                tenNhom = x.Ve.nhomDoiTuong.tenNhom
            })
            .Select(g => new
            {
                g.Key.nhomDoiTuongId,
                g.Key.tenNhom,
                tongSoLuot = g.Count(),
                tyLePhanTram = luotDis.Count > 0 ? Math.Round((double)g.Count() / luotDis.Count * 100, 2) : 0
            })
            .ToList();

        return new
        {
            tongSoLuotDiToanHeThong = luotDis.Count,
            chiTietNhom = ketQua
        };
    }

    // Xử lý Thống kê doanh thu
    // T16.09 [Service] Thống kê doanh thu
    public async Task<dynamic> thongKeDoanhThu(DateTime tuNgay, DateTime denNgay)
    {
        var donHangs = await _context.DonHangs
            .AsNoTracking()
            .Where(x => (x.trangThai == "DaThanhToan" || x.trangThai == "MienPhi") && x.ngayTao >= tuNgay && x.ngayTao <= denNgay)
            .ToListAsync();

        var tongGiaGoc = donHangs.Sum(x => x.tongGiaGoc);
        var tongTroGiaMienGiam = donHangs.Sum(x => x.tongMienGiam);
        var tongDoanhThuThucThu = tongGiaGoc - tongTroGiaMienGiam;

        return new
        {
            tongSoDonHang = donHangs.Count,
            tongGiaGoc,
            tongTroGiaMienGiam,
            tongDoanhThuThucThu
        };
    }

    // Xử lý Thống kê vé miễn phí
    // T17.03 [Service] Đếm lượt đi và vé: miễn phí (khách trả 0đ) / tốn tiền
    public async Task<dynamic> thongKeVeMienPhi(DateTime tuNgay, DateTime denNgay, int? tuyenXeId)
    {
        var luotDi = _context.LuotDis.AsNoTracking()
            .Where(x => x.trangThai == "HopLe" && x.congNhanLuc >= tuNgay && x.congNhanLuc <= denNgay);
        var ve = _context.Ves.AsNoTracking()
            .Where(x => x.ngayPhatHanh >= tuNgay && x.ngayPhatHanh <= denNgay);

        // Lọc tuyến giống báo cáo tổng hợp. Thẻ miễn phí không gắn tuyến nên lượt đi phải xét theo chuyến đã quét
        if (tuyenXeId.HasValue)
        {
            luotDi = luotDi.Where(x => x.Ve.tuyenXeId == tuyenXeId || x.NhatKyQuetVe.PhienSoatVe.chuyenXe.loTrinh.tuyenXeId == tuyenXeId);
            ve = ve.Where(x => x.tuyenXeId == tuyenXeId);
        }

        // Miễn phí = giá gốc trừ hết miễn giảm còn 0đ (thẻ miễn phí hoặc vé được giảm 100%)
        var tongLuotDi = await luotDi.CountAsync();
        var luotDiMienPhi = await luotDi.CountAsync(x => x.Ve.chiTietDonHang.donGiaGoc <= x.Ve.chiTietDonHang.mienGiamMoiVe);
        var tongVe = await ve.CountAsync();
        var veMienPhi = await ve.CountAsync(x => x.chiTietDonHang.donGiaGoc <= x.chiTietDonHang.mienGiamMoiVe);

        return new
        {
            luotDiMienPhi,
            luotDiTonTien = tongLuotDi - luotDiMienPhi,
            veMienPhi,
            veTonTien = tongVe - veMienPhi
        };
    }
}
