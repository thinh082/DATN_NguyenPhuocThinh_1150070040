using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Server.Commons;
using Server.Entities;
using Server.Models;
using Server.Services;
using System.Text;

namespace Server.Controllers;

public partial class AdminController
{
    [HttpGet("yeu-cau-hoan-tien")]
    public async Task<IActionResult> YeuCauHoanTien([FromQuery] string? trangThai, [FromQuery] int? trang, [FromQuery] int? soLuong)
    {
        if (trangThai is not (null or YeuCauHuyVe.ChoHoanTien or YeuCauHuyVe.DaHoanTien or YeuCauHuyVe.TuChoi))
            return BadRequest(KetQuaPhanHoi.ThatBai("Trạng thái không hợp lệ.", 400));

        var query = db.YeuCauHuyVes.AsNoTracking()
            .Where(x => trangThai == null || x.trangThai == trangThai).OrderByDescending(x => x.id);
        var rows = query.Select(x => new
        {
            x.id, x.ve.maVe, x.donHang.maDonHang, x.nguoiDung.hoTen, x.trangThai, x.soTienHoan,
            x.nganHang, soTaiKhoan = "****" + x.soTaiKhoanCuoi, x.taoLuc
        });
        if (trang is not > 0)
            return Ok(KetQuaPhanHoi.ThanhCong(await rows.Take(200).ToListAsync()));

        var size = soLuong is > 0 ? Math.Min(soLuong.Value, 100) : 20;
        var total = await query.CountAsync();
        var offset = (trang.Value - 1L) * size;
        var items = offset < total ? await rows.Skip((int)offset).Take(size).ToListAsync() : [];
        return Ok(KetQuaPhanHoi.ThanhCong(new { tongSo = total, trang, soLuong = size, danhSach = items }));
    }

    [HttpGet("yeu-cau-hoan-tien/{id:long}")]
    public async Task<IActionResult> ChiTietHoanTien(long id, [FromServices] IMatMaService matMa)
    {
        Response.Headers.CacheControl = "no-store";
        var x = await db.YeuCauHuyVes.AsNoTracking().Where(x => x.id == id).Select(x => new
        {
            x.id, x.ve.maVe, x.donHang.maDonHang, x.nguoiDung.hoTen, x.trangThai,
            x.soTienHoan, x.soTienVe, x.phanTramHoan, x.nganHang, x.tenChuTaiKhoan, x.sdtLienHe, x.lyDo,
            x.soTaiKhoanCuoi, maHoa = x.trangThai == YeuCauHuyVe.ChoHoanTien ? x.soTaiKhoanMaHoa : null,
            x.taoLuc, x.xuLyLuc, x.maGiaoDichHoan, x.ghiChuXuLy
        }).SingleOrDefaultAsync();
        if (x == null) return NotFound(KetQuaPhanHoi.ThatBai("Không tìm thấy yêu cầu.", 404));
        return Ok(KetQuaPhanHoi.ThanhCong(new
        {
            x.id, x.maVe, x.maDonHang, x.hoTen, x.trangThai, x.soTienVe, x.phanTramHoan, x.soTienHoan,
            x.nganHang, x.tenChuTaiKhoan, x.sdtLienHe, x.lyDo, x.taoLuc, x.xuLyLuc, x.maGiaoDichHoan, x.ghiChuXuLy,
            soTaiKhoan = x.maHoa == null ? "****" + x.soTaiKhoanCuoi : Encoding.UTF8.GetString(matMa.GiaiMaAes(x.maHoa))
        }));
    }

    [HttpPost("yeu-cau-hoan-tien/{id:long}/da-hoan")]
    public Task<IActionResult> DaHoanTien(long id, [FromBody] XuLyHoanTienDto dto) => XuLyHoanTien(id, dto, true);

    [HttpPost("yeu-cau-hoan-tien/{id:long}/tu-choi")]
    public Task<IActionResult> TuChoiHoanTien(long id, [FromBody] XuLyHoanTienDto dto) => XuLyHoanTien(id, dto, false);

    // Xử lý Hoàn tiền
    // T5.05 [API] Xác nhận đã hoàn / từ chối
    private async Task<IActionResult> XuLyHoanTien(long id, XuLyHoanTienDto dto, bool daHoan)
    {
        if (!int.TryParse(User.FindFirst("id")?.Value, out var adminId)) return Forbid();
        var ma = daHoan ? dto.maGiaoDichHoan?.Trim() : null;
        var ghiChu = dto.ghiChu?.Trim();
        if (daHoan && (string.IsNullOrEmpty(ma) || ma.Length > 100))
            return BadRequest(KetQuaPhanHoi.ThatBai("Cần nhập mã giao dịch từ 1 đến 100 ký tự.", 400));
        if ((!daHoan && string.IsNullOrEmpty(ghiChu)) || ghiChu?.Length > 500)
            return BadRequest(KetQuaPhanHoi.ThatBai("Lý do từ chối là bắt buộc và tối đa 500 ký tự.", 400));

        var trangThai = daHoan ? YeuCauHuyVe.DaHoanTien : YeuCauHuyVe.TuChoi;
        var now = DateTime.UtcNow;
        var updated = await db.YeuCauHuyVes.Where(x => x.id == id && x.trangThai == YeuCauHuyVe.ChoHoanTien)
            .ExecuteUpdateAsync(set => set.SetProperty(x => x.trangThai, trangThai)
                .SetProperty(x => x.xuLyLuc, now).SetProperty(x => x.nguoiXuLyId, adminId)
                .SetProperty(x => x.maGiaoDichHoan, ma).SetProperty(x => x.ghiChuXuLy, ghiChu));
        if (updated == 1) return Ok(KetQuaPhanHoi.ThanhCong(new { id, trangThai }));
        return await db.YeuCauHuyVes.AnyAsync(x => x.id == id)
            ? Conflict(KetQuaPhanHoi.ThatBai("Yêu cầu đã được xử lý.", 409))
            : NotFound(KetQuaPhanHoi.ThatBai("Không tìm thấy yêu cầu.", 404));
    }
}
