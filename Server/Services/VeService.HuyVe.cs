using System.Data;
using System.Text;
using System.Text.RegularExpressions;
using Microsoft.EntityFrameworkCore;
using Server.Entities;
using Server.Models;

namespace Server.Services;

public partial class VeService
{
    private static readonly TimeSpan ThoiHanHuyVe = TimeSpan.FromMinutes(15);

    internal static DieuKienHuyVeDto tinhDieuKienHuy(Ve ve, bool daDi, DateTime now)
    {
        var ct = ve.chiTietDonHang;
        var soTienVe = ct.donGiaGoc - ct.mienGiamMoiVe;
        var phanTram = ct.giaVe.phanTramHoan;
        var han = DateTime.SpecifyKind(ve.ngayPhatHanh + ThoiHanHuyVe, DateTimeKind.Utc);
        var lyDo = (ve.trangThai, ve.hetHanLuc > now, now < han, daDi, phanTram, soTienVe) switch
        {
            (not "HoatDong", _, _, _, _, _) => "Vé không còn hoạt động.",
            (_, false, _, _, _, _) => "Vé đã hết hạn sử dụng.",
            (_, _, false, _, _, _) => "Đã hết thời hạn hủy vé.",
            (_, _, _, true, _, _) => "Vé đã có lượt đi hợp lệ.",
            (_, _, _, _, null, _) => "Biểu giá này không cho phép hủy.",
            (_, _, _, _, _, <= 0) => "Vé có giá thực trả 0đ không được hủy.",
            _ => null
        };
        var tienHoan = lyDo == null
            ? Math.Min(decimal.Floor(soTienVe), decimal.Round(soTienVe * phanTram!.Value / 100, 0, MidpointRounding.AwayFromZero))
            : (decimal?)null;
        return new(lyDo == null, lyDo, soTienVe, phanTram, tienHoan, han);
    }

    public async Task<DieuKienHuyVeDto> layDieuKienHuy(int nguoiDungId, Guid maVe)
    {
        var row = await _context.Ves.AsNoTracking()
            .Where(x => x.maVe == maVe && x.nguoiDungId == nguoiDungId)
            .Include(x => x.chiTietDonHang).ThenInclude(x => x.giaVe)
            .Select(x => new { Ve = x, DaDi = x.LuotDis.Any(d => d.trangThai == "HopLe") })
            .SingleOrDefaultAsync() ?? throw new KeyNotFoundException("Không tìm thấy vé.");
        return tinhDieuKienHuy(row.Ve, row.DaDi, DateTime.UtcNow);
    }

    // Xử lý Hủy vé
    // T5.03 [Service] Kiểm điều kiện, khóa vé, tạo YeuCauHuyVe
    public async Task<dynamic> huyVe(int nguoiDungId, HuyVeDto thongTin)
    {
        var nganHang = thongTin.nganHang?.Trim() ?? "";
        var ten = thongTin.tenChuTaiKhoan?.Trim() ?? "";
        var stk = thongTin.soTaiKhoan?.Trim() ?? "";
        var sdt = thongTin.sdtLienHe?.Trim() ?? "";
        var lyDo = thongTin.lyDo?.Trim();
        if (!Regex.IsMatch(stk, @"\A[0-9]{6,20}\z"))
            throw new ArgumentException("Số tài khoản phải có từ 6 đến 20 chữ số.");
        if (nganHang.Length is 0 or > 100 || ten.Length is 0 or > 150 ||
            !ten.Any(char.IsLetter) || nganHang.Any(char.IsControl) || ten.Any(char.IsControl))
            throw new ArgumentException("Ngân hàng hoặc tên chủ tài khoản không hợp lệ.");
        if (sdt.Length > 15 || !Regex.IsMatch(sdt, @"\A\+?[0-9]{8,15}\z"))
            throw new ArgumentException("Số điện thoại liên hệ không hợp lệ.");
        if (lyDo?.Length > 500) throw new ArgumentException("Lý do tối đa 500 ký tự.");

        await using var tx = await _context.Database.BeginTransactionAsync(IsolationLevel.Serializable);
        // Khóa cập nhật vé trước khi kiểm tra yêu cầu trùng và lượt đi.
        var ve = await _context.Ves
            .FromSqlInterpolated($"SELECT * FROM dbo.Ve WITH (UPDLOCK) WHERE maVe = {thongTin.maVe} AND nguoiDungId = {nguoiDungId}")
            .SingleOrDefaultAsync() ?? throw new KeyNotFoundException("Không tìm thấy vé.");
        if (await _context.YeuCauHuyVes.AnyAsync(x => x.veId == ve.id))
            throw new InvalidOperationException("Vé đã có yêu cầu hoàn tiền.");

        await _context.Entry(ve).Reference(x => x.chiTietDonHang).LoadAsync();
        await _context.Entry(ve.chiTietDonHang).Reference(x => x.giaVe).LoadAsync();
        var daDi = await _context.LuotDis.AnyAsync(x => x.veId == ve.id && x.trangThai == "HopLe");
        var now = DateTime.UtcNow;
        var dieuKien = tinhDieuKienHuy(ve, daDi, now);
        if (!dieuKien.coTheHuy) throw new ArgumentException(dieuKien.lyDo);

        var yeuCau = new YeuCauHuyVe
        {
            veId = ve.id, nguoiDungId = nguoiDungId, donHangId = ve.chiTietDonHang.donHangId,
            lyDo = string.IsNullOrEmpty(lyDo) ? null : lyDo, taoLuc = now,
            soTienVe = dieuKien.soTienVe, phanTramHoan = dieuKien.phanTramHoan!.Value,
            soTienHoan = dieuKien.soTienHoan!.Value, nganHang = nganHang, tenChuTaiKhoan = ten, sdtLienHe = sdt,
            soTaiKhoanMaHoa = _matMaService.MaHoaAes(Encoding.UTF8.GetBytes(stk)),
            soTaiKhoanCuoi = stk[^4..]
        };
        ve.trangThai = "ThuHoi";
        _context.NhatKyThuHoiVes.Add(new NhatKyThuHoiVe
        {
            veId = ve.id, hanhDong = ve.trangThai, lyDo = "Hành khách hủy vé và yêu cầu hoàn tiền.",
            nguoiThucHienId = nguoiDungId, ngayTao = now
        });
        _context.YeuCauHuyVes.Add(yeuCau);
        await _context.SaveChangesAsync();
        await tx.CommitAsync();
        return new { yeuCau.id, yeuCau.trangThai, yeuCau.soTienHoan };
    }

    public async Task<dynamic> layYeuCauHoanTien(int nguoiDungId) =>
        await _context.YeuCauHuyVes.AsNoTracking().Where(x => x.nguoiDungId == nguoiDungId)
            .OrderByDescending(x => x.id).Select(x => new
            {
                x.id, x.ve.maVe, x.trangThai, x.soTienVe, x.phanTramHoan, x.soTienHoan, x.nganHang,
                soTaiKhoan = "****" + x.soTaiKhoanCuoi, x.taoLuc, x.xuLyLuc, x.maGiaoDichHoan, x.ghiChuXuLy
            }).ToListAsync();
}
