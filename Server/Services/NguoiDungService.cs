using Microsoft.EntityFrameworkCore;
using Server.Data;
using Server.Entities;
using Server.Models;
using Microsoft.AspNetCore.Identity;

namespace Server.Services;

public interface INguoiDungService
{
    Task<dynamic> layDanhSachNguoiDung();
    Task<dynamic> layChiTietNguoiDung(int id);
    Task<dynamic> luuNguoiDung(NguoiDungDto thongTin);
    Task<dynamic> capNhatTrangThai(int id, bool trangThai);
}

public class NguoiDungService : INguoiDungService
{
    private readonly SmartBusDbContext _context;
    private readonly IMatMaService? _matMaService;

    public NguoiDungService(SmartBusDbContext context, IMatMaService? matMaService = null)
    {
        _context = context;
        _matMaService = matMaService;
    }

    private string? GiaiMaCccd(byte[]? cccdMaHoa, string? cccdCu) =>
        cccdMaHoa != null && _matMaService != null ? _matMaService.GiaiMaChuoiAes(cccdMaHoa) : cccdCu;

    private void GanCccd(NguoiDung user, string? cccd)
    {
        if (string.IsNullOrWhiteSpace(cccd))
        {
            user.cccd = null;
            user.cccdMaHoa = null;
            user.cccdBam = null;
            return;
        }
        var trimmed = cccd.Trim();
        if (_matMaService != null)
        {
            user.cccd = null;
            user.cccdMaHoa = _matMaService.MaHoaChuoiAes(trimmed);
            user.cccdBam = _matMaService.BamTraCuu(trimmed);
        }
        else
        {
            user.cccd = trimmed;
        }
    }

    public async Task<dynamic> layDanhSachNguoiDung()
    {
        var raw = await _context.NguoiDungs
            .AsNoTracking()
            .Select(x => new
            {
                x.id,
                x.hoTen,
                x.soDienThoai,
                x.email,
                x.cccd,
                x.cccdMaHoa,
                x.vaiTro,
                x.trangThai,
                x.ngayTao
            })
            .ToListAsync();

        return raw.Select(x => new
        {
            x.id,
            x.hoTen,
            soDienThoai = SoatVeService.CheSo(x.soDienThoai, 3, 2),
            x.email,
            cccd = SoatVeService.CheSo(GiaiMaCccd(x.cccdMaHoa, x.cccd), 3, 4),
            x.vaiTro,
            x.trangThai,
            x.ngayTao
        }).ToList();
    }

    public async Task<dynamic> layChiTietNguoiDung(int id)
    {
        var raw = await _context.NguoiDungs
            .AsNoTracking()
            .Where(x => x.id == id)
            .Select(x => new
            {
                x.id,
                x.hoTen,
                x.soDienThoai,
                x.email,
                x.cccd,
                x.cccdMaHoa,
                x.vaiTro,
                x.trangThai,
                x.ngayTao,
                x.ngayCapNhat
            })
            .FirstOrDefaultAsync();

        if (raw == null) return null!;

        return new
        {
            raw.id,
            raw.hoTen,
            soDienThoai = SoatVeService.CheSo(raw.soDienThoai, 3, 2),
            raw.email,
            cccd = SoatVeService.CheSo(GiaiMaCccd(raw.cccdMaHoa, raw.cccd), 3, 4),
            raw.vaiTro,
            raw.trangThai,
            raw.ngayTao,
            raw.ngayCapNhat
        };
    }

    // T15.05 [Service] Lưu tài khoản
    public async Task<dynamic> luuNguoiDung(NguoiDungDto thongTin)
    {
        if (thongTin.id == 0)
        {
            if (string.IsNullOrWhiteSpace(thongTin.hoTen) || string.IsNullOrWhiteSpace(thongTin.matKhau) || thongTin.matKhau.Length < 8)
                throw new ArgumentException("Cần họ tên và mật khẩu ít nhất 8 ký tự.");
            if (thongTin.vaiTro != "NhanVienSoatVe" && thongTin.vaiTro != "HanhKhach") throw new ArgumentException("Vai trò không hợp lệ.");
            var nguoiDungMoi = new NguoiDung
            {
                hoTen = thongTin.hoTen,
                soDienThoai = string.IsNullOrWhiteSpace(thongTin.soDienThoai) ? null : thongTin.soDienThoai.Trim(),
                email = string.IsNullOrWhiteSpace(thongTin.email) ? null : thongTin.email.Trim(),
                matKhauBam = "",
                vaiTro = string.IsNullOrWhiteSpace(thongTin.vaiTro) ? "HanhKhach" : thongTin.vaiTro,
                trangThai = thongTin.trangThai,
                ngayTao = DateTime.UtcNow,
                ngayCapNhat = DateTime.UtcNow
            };
            GanCccd(nguoiDungMoi, thongTin.cccd);

            nguoiDungMoi.matKhauBam = new PasswordHasher<NguoiDung>().HashPassword(nguoiDungMoi, thongTin.matKhau);

            await _context.NguoiDungs.AddAsync(nguoiDungMoi);
            await _context.SaveChangesAsync();

            return new { id = nguoiDungMoi.id, thongBao = "Thêm mới người dùng thành công" };
        }
        else
        {
            var tonTai = await _context.NguoiDungs.FirstOrDefaultAsync(x => x.id == thongTin.id);
            if (tonTai == null)
            {
                return null!;
            }

            tonTai.hoTen = thongTin.hoTen;
            if (thongTin.soDienThoai == null || !thongTin.soDienThoai.Contains('*'))
                tonTai.soDienThoai = string.IsNullOrWhiteSpace(thongTin.soDienThoai) ? null : thongTin.soDienThoai.Trim();
            tonTai.email = string.IsNullOrWhiteSpace(thongTin.email) ? null : thongTin.email.Trim();
            if (thongTin.cccd == null || !thongTin.cccd.Contains('*'))
                GanCccd(tonTai, thongTin.cccd);
            tonTai.vaiTro = string.IsNullOrWhiteSpace(thongTin.vaiTro) ? tonTai.vaiTro : thongTin.vaiTro;
            tonTai.trangThai = thongTin.trangThai;
            tonTai.ngayCapNhat = DateTime.UtcNow;

            await _context.SaveChangesAsync();

            return new { id = tonTai.id, thongBao = "Cập nhật người dùng thành công" };
        }
    }

    // Xử lý Khóa tài khoản
    // T15.07 [Service] Khóa / mở tài khoản
    public async Task<dynamic> capNhatTrangThai(int id, bool trangThai)
    {
        var tonTai = await _context.NguoiDungs.FirstOrDefaultAsync(x => x.id == id);
        if (tonTai == null) return false;

        tonTai.trangThai = trangThai;
        tonTai.ngayCapNhat = DateTime.UtcNow;
        await _context.SaveChangesAsync();

        return true;
    }
}
