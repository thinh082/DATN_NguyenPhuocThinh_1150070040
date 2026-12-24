using System.Text.Json;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Server.Data;
using Server.Entities;
using Server.Services;

namespace Server.Tests;

public class BaoCaoVeMienPhiTests
{
    // Tạo 1 vé trả tiền, 1 vé giảm 100%, 1 thẻ 0đ trong khoảng ngày riêng rồi hoàn tác, không để lại dữ liệu
    [Fact]
    public async Task CountsFreeAndPaidByAmountThePassengerPaid()
    {
        var root = Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "../../../../Server"));
        var config = new ConfigurationBuilder().SetBasePath(root).AddJsonFile("appsettings.json").AddJsonFile("appsettings.Development.json", optional: true).Build();
        var options = new DbContextOptionsBuilder<SmartBusDbContext>().UseSqlServer(config.GetConnectionString("DefaultConnection")).Options;
        await using var db = new SmartBusDbContext(options);
        await using var tx = await db.Database.BeginTransactionAsync();

        var luc = new DateTime(2001, 1, 2, 0, 0, 0, DateTimeKind.Utc);
        var userId = await db.NguoiDungs.Select(x => x.id).FirstAsync();
        var khoaId = await db.KhoaKySos.Select(x => x.id).FirstAsync();
        var trip = await db.ChuyenXes.Include(x => x.loTrinh).FirstAsync();
        var tuyenId = trip.loTrinh.tuyenXeId;
        var tuyenKhac = await db.TuyenXes.Where(x => x.id != tuyenId).Select(x => x.id).FirstAsync();
        var giaLuot = await db.GiaVes.FirstAsync(x => x.maLoaiVe == "VeLuot");
        var giaThe = await db.GiaVes.FirstAsync(x => x.maLoaiVe == ChinhSachTuyen.TheMienPhi);

        var device = new ThietBiSoatVe { maThietBi = Guid.NewGuid(), tenThietBi = "Test bao cao", trangThai = true, ngayDangKy = luc };
        db.ThietBiSoatVes.Add(device);
        await db.SaveChangesAsync();
        var phien = new PhienSoatVe { id = Guid.NewGuid(), thietBiSoatVeId = device.id, nhanVienId = userId, chuyenXeId = trip.id, batDauLuc = luc };
        db.PhienSoatVes.Add(phien);

        var soThuTu = 0;
        async Task ThemVe(GiaVe gia, decimal goc, decimal giam, int? tuyen, int soLuot)
        {
            var don = new DonHang { maDonHang = Guid.NewGuid(), maYeuCau = Guid.NewGuid(), nguoiDungId = userId, tongGiaGoc = goc, tongMienGiam = giam,
                trangThai = goc > giam ? "DaThanhToan" : "MienPhi", ngayTao = luc, hetHanLuc = luc.AddMinutes(30) };
            var chiTiet = new ChiTietDonHang { donHang = don, giaVeId = gia.id, soLuong = 1, donGiaGoc = goc, mienGiamMoiVe = giam };
            var ve = new Ve { maVe = Guid.NewGuid(), chiTietDonHang = chiTiet, soThuTu = 1, nguoiDungId = userId, maLoaiVe = gia.maLoaiVe, nhomDoiTuongId = gia.nhomDoiTuongId,
                tuyenXeId = tuyen, khoaKySoId = khoaId, phienBanDuLieu = 1, duLieuDaKy = new byte[] { 1 }, chuKy = new byte[64], biMatTotpMaHoa = new byte[48],
                phienBanKhoaBaoVe = "v1", chuKyTotpGiay = 30, soChuSoTotp = 8, hieuLucTu = luc, hetHanLuc = luc.AddDays(30), trangThai = "HoatDong", ngayPhatHanh = luc };
            db.Ves.Add(ve);
            await db.SaveChangesAsync();
            for (var i = 0; i < soLuot; i++)
            {
                var log = new NhatKyQuetVe { maSuKien = Guid.NewGuid(), PhienSoatVe = phien, thietBiSoatVe = device, soThuTuThietBi = ++soThuTu, veId = ve.id, phuongThuc = "Qr", cheDo = "Online", thoiDiemQuet = luc, ketQuaTaiThietBi = "ChapNhan" };
                db.LuotDis.Add(new LuotDi { NhatKyQuetVe = log, veId = ve.id, maLoaiVe = ve.maLoaiVe, trangThai = "HopLe", congNhanLuc = luc });
            }
            await db.SaveChangesAsync();
        }

        await ThemVe(giaLuot, 7000, 0, tuyenId, 1);
        await ThemVe(giaLuot, 7000, 7000, tuyenId, 1);
        await ThemVe(giaThe, 0, 0, null, 2);

        async Task<int[]> Dem(DateTime tu, int? tuyen)
        {
            var kq = JsonSerializer.SerializeToElement((object)await new BaoCaoService(db).thongKeVeMienPhi(tu, tu.AddDays(2), tuyen));
            return new[] { "luotDiMienPhi", "luotDiTonTien", "veMienPhi", "veTonTien" }.Select(x => kq.GetProperty(x).GetInt32()).ToArray();
        }

        Assert.Equal(new[] { 3, 1, 2, 1 }, await Dem(luc.AddDays(-1), null));
        // Lọc tuyến: thẻ miễn phí vẫn tính lượt đi theo chuyến, không tính vé phát hành
        Assert.Equal(new[] { 3, 1, 1, 1 }, await Dem(luc.AddDays(-1), tuyenId));
        Assert.Equal(new[] { 0, 0, 0, 0 }, await Dem(luc.AddDays(-1), tuyenKhac));
        Assert.Equal(new[] { 0, 0, 0, 0 }, await Dem(luc.AddDays(-10), null));
    }
}
