using System.Security.Claims;
using System.Text;
using System.Text.Json;
using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Server.Controllers;
using Server.Data;
using Server.Entities;
using Server.Models;
using Server.Services;

namespace Server.Tests;

public class HuyVeHoanTienTests
{
    private const string SoTaiKhoan = "001234567890";

    [Fact]
    public Task HuyVe_ThuHoiVaHoanTheoTienThucTra_ChiTietStkVaChuyenTrangThai() =>
        VoiVeMoi(async (db, service, crypto, ve, _) =>
        {
            var dieuKien = await service.layDieuKienHuy(ve.nguoiDungId, ve.maVe);
            Assert.True(dieuKien.coTheHuy);
            Assert.Equal(7000m, dieuKien.soTienVe);
            Assert.Equal(6300m, dieuKien.soTienHoan);

            var wallet = JsonSerializer.SerializeToElement((object)await service.layDanhSachVeNguoiDung(ve.nguoiDungId));
            Assert.True(wallet.EnumerateArray().Single(x => x.GetProperty("id").GetInt64() == ve.id).GetProperty("coTheHuy").GetBoolean());

            await service.huyVe(ve.nguoiDungId, ThongTin(ve.maVe));
            var request = await db.YeuCauHuyVes.AsNoTracking().SingleAsync(x => x.veId == ve.id);
            Assert.Equal("ThuHoi", await db.Ves.Where(x => x.id == ve.id).Select(x => x.trangThai).SingleAsync());
            Assert.True(await db.NhatKyThuHoiVes.AnyAsync(x => x.veId == ve.id && x.hanhDong == "ThuHoi" && x.nguoiThucHienId == ve.nguoiDungId));
            Assert.Equal(YeuCauHuyVe.ChoHoanTien, request.trangThai);
            Assert.Equal(6300m, request.soTienHoan);
            Assert.Equal("7890", request.soTaiKhoanCuoi);
            Assert.DoesNotContain(SoTaiKhoan, Encoding.UTF8.GetString(request.soTaiKhoanMaHoa));
            Assert.Equal(SoTaiKhoan, Encoding.UTF8.GetString(crypto.GiaiMaAes(request.soTaiKhoanMaHoa)));
            Assert.ThrowsAny<System.Security.Cryptography.CryptographicException>(() =>
                crypto.GiaiMaAes(request.soTaiKhoanMaHoa.Select((x, i) => i == 0 ? (byte)(x ^ 1) : x).ToArray()));
            await Assert.ThrowsAsync<InvalidOperationException>(async () => await service.huyVe(ve.nguoiDungId, ThongTin(ve.maVe)));

            wallet = JsonSerializer.SerializeToElement((object)await service.layDanhSachVeNguoiDung(ve.nguoiDungId));
            Assert.DoesNotContain(wallet.EnumerateArray(), x => x.GetProperty("id").GetInt64() == ve.id);
            var history = JsonSerializer.SerializeToElement((object)await service.layYeuCauHoanTien(ve.nguoiDungId));
            Assert.Equal("****7890", history.EnumerateArray().Single(x => x.GetProperty("id").GetInt64() == request.id).GetProperty("soTaiKhoan").GetString());

            var (controller, adminId) = await Admin(db);
            var list = Assert.IsType<OkObjectResult>(await controller.YeuCauHoanTien("ChoHoanTien", 1, 20));
            Assert.DoesNotContain(SoTaiKhoan, JsonSerializer.Serialize(list.Value));
            var detail = Assert.IsType<OkObjectResult>(await controller.ChiTietHoanTien(request.id, crypto));
            Assert.Contains(SoTaiKhoan, JsonSerializer.Serialize(detail.Value));
            Assert.IsType<BadRequestObjectResult>(await controller.DaHoanTien(request.id, new(null, null)));
            Assert.IsType<BadRequestObjectResult>(await controller.TuChoiHoanTien(request.id, new(null, "  ")));
            Assert.IsType<OkObjectResult>(await controller.DaHoanTien(request.id, new("TEST-123", null)));
            Assert.IsType<ConflictObjectResult>(await controller.TuChoiHoanTien(request.id, new(null, "Đã xử lý")));
            request = await db.YeuCauHuyVes.AsNoTracking().SingleAsync(x => x.id == request.id);
            Assert.Equal(YeuCauHuyVe.DaHoanTien, request.trangThai);
            Assert.Equal("TEST-123", request.maGiaoDichHoan);
            Assert.Equal(adminId, request.nguoiXuLyId);
            Assert.NotNull(request.xuLyLuc);
            detail = Assert.IsType<OkObjectResult>(await controller.ChiTietHoanTien(request.id, crypto));
            Assert.DoesNotContain(SoTaiKhoan, JsonSerializer.Serialize(detail.Value));
            Assert.Contains("****7890", JsonSerializer.Serialize(detail.Value));
        });

    [Fact]
    public Task TuChoiHoanTien_GiuVeThuHoiVaLuuLyDo() =>
        VoiVeMoi(async (db, service, _, ve, _) =>
        {
            await service.huyVe(ve.nguoiDungId, ThongTin(ve.maVe));
            var id = await db.YeuCauHuyVes.Where(x => x.veId == ve.id).Select(x => x.id).SingleAsync();
            var (controller, _) = await Admin(db);

            Assert.IsType<OkObjectResult>(await controller.TuChoiHoanTien(id, new(null, "Sai thông tin người nhận")));
            Assert.IsType<ConflictObjectResult>(await controller.DaHoanTien(id, new("TEST-456", null)));
            var request = await db.YeuCauHuyVes.AsNoTracking().SingleAsync(x => x.id == id);
            Assert.Equal(YeuCauHuyVe.TuChoi, request.trangThai);
            Assert.Equal("Sai thông tin người nhận", request.ghiChuXuLy);
            Assert.Null(request.maGiaoDichHoan);
            Assert.Equal("ThuHoi", await db.Ves.Where(x => x.id == ve.id).Select(x => x.trangThai).SingleAsync());
        });

    private static async Task<(AdminController Controller, int Id)> Admin(SmartBusDbContext db)
    {
        var id = await db.NguoiDungs.Where(x => x.vaiTro == "QuanTriVien").Select(x => x.id).FirstAsync();
        return (new AdminController(db)
        {
            ControllerContext = new ControllerContext
            {
                HttpContext = new DefaultHttpContext
                {
                    User = new ClaimsPrincipal(new ClaimsIdentity([new Claim("id", id.ToString())], "test"))
                }
            }
        }, id);
    }

    [Theory]
    [InlineData("QuaHan")]
    [InlineData("CoLuotDi")]
    [InlineData("KhongChoHuy")]
    [InlineData("NguoiKhac")]
    [InlineData("MienPhi")]
    public Task HuyVe_TuChoiKhiKhongDuDieuKien(string tinhHuong) =>
        VoiVeMoi(async (db, service, _, ve, fare) =>
        {
            switch (tinhHuong)
            {
                case "QuaHan":
                    await db.Ves.Where(x => x.id == ve.id)
                        .ExecuteUpdateAsync(set => set.SetProperty(x => x.ngayPhatHanh, DateTime.UtcNow.AddMinutes(-16)));
                    break;
                case "CoLuotDi":
                    await GhiLuotDi(db, ve);
                    break;
                case "KhongChoHuy":
                    fare.phanTramHoan = null;
                    await db.SaveChangesAsync();
                    break;
                case "MienPhi":
                    await db.ChiTietDonHangs.Where(x => x.id == ve.chiTietDonHangId)
                        .ExecuteUpdateAsync(set => set.SetProperty(x => x.mienGiamMoiVe, x => x.donGiaGoc));
                    break;
            }

            db.ChangeTracker.Clear();
            if (tinhHuong == "NguoiKhac")
            {
                var id = await db.NguoiDungs.Where(x => x.id != ve.nguoiDungId).Select(x => x.id).FirstAsync();
                await Assert.ThrowsAsync<KeyNotFoundException>(() => service.layDieuKienHuy(id, ve.maVe));
                await Assert.ThrowsAsync<KeyNotFoundException>(async () => await service.huyVe(id, ThongTin(ve.maVe)));
            }
            else
            {
                Assert.False((await service.layDieuKienHuy(ve.nguoiDungId, ve.maVe)).coTheHuy);
                await Assert.ThrowsAsync<ArgumentException>(async () => await service.huyVe(ve.nguoiDungId, ThongTin(ve.maVe)));
            }
            Assert.False(await db.YeuCauHuyVes.AnyAsync(x => x.veId == ve.id));
            Assert.Equal("HoatDong", await db.Ves.Where(x => x.id == ve.id).Select(x => x.trangThai).SingleAsync());
        });

    private static async Task GhiLuotDi(SmartBusDbContext db, Ve ve)
    {
        var device = new ThietBiSoatVe
        {
            maThietBi = Guid.NewGuid(), tenThietBi = "Test HuyVeHoanTien",
            trangThai = true, ngayDangKy = DateTime.UtcNow
        };
        var session = new PhienSoatVe
        {
            id = Guid.NewGuid(), thietBiSoatVe = device, batDauLuc = DateTime.UtcNow,
            nhanVienId = await db.NguoiDungs.Where(x => x.vaiTro == "NhanVienSoatVe").Select(x => x.id).FirstAsync(),
            chuyenXeId = await db.ChuyenXes.Select(x => x.id).FirstAsync()
        };
        var log = new NhatKyQuetVe
        {
            veId = ve.id, PhienSoatVe = session, thietBiSoatVe = device, maSuKien = Guid.NewGuid(),
            soThuTuThietBi = 1, phuongThuc = "Qr", cheDo = "Online",
            ketQuaTaiThietBi = "ChapNhan", thoiDiemQuet = DateTime.UtcNow
        };
        db.LuotDis.Add(new LuotDi { NhatKyQuetVe = log, veId = ve.id, maLoaiVe = ve.maLoaiVe, trangThai = "HopLe" });
        await db.SaveChangesAsync();
    }

    private static HuyVeDto ThongTin(Guid maVe) => new(maVe, "Ngân hàng thử nghiệm", SoTaiKhoan, "Nguyễn Văn A", "0901234567", null);

    private static async Task VoiVeMoi(Func<SmartBusDbContext, VeService, IMatMaService, Ve, GiaVe, Task> test)
    {
        var project = Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "../../../../Server"));
        var config = new ConfigurationBuilder().SetBasePath(project).AddJsonFile("appsettings.json")
            .AddJsonFile("appsettings.Development.json", optional: true)
            .AddUserSecrets(typeof(SmartBusDbContext).Assembly, optional: true).Build();
        var options = new DbContextOptionsBuilder<SmartBusDbContext>().UseSqlServer(config.GetConnectionString("DefaultConnection")).Options;
        await using var db = new SmartBusDbContext(options);
        var crypto = new MatMaService(config);
        var service = new VeService(db, crypto, new SigningKeyService(config));
        var user = await db.NguoiDungs.AsNoTracking().FirstAsync(x => x.vaiTro == "HanhKhach");
        var nhom = await db.NhomDoiTuongs.FirstAsync(x => !x.canXacMinh);
        var fare = new GiaVe
        {
            maLoaiVe = "VeLuot", nhomDoiTuongId = nhom.id, giaGoc = 20000, phanTramHoan = 90,
            hieuLucTu = DateTime.UtcNow, trangThai = false
        };
        var order = new DonHang
        {
            maDonHang = Guid.NewGuid(), maYeuCau = Guid.NewGuid(), nguoiDungId = user.id,
            tongGiaGoc = 8000, tongMienGiam = 1000, trangThai = "ChoThanhToan",
            ngayTao = DateTime.UtcNow, hetHanLuc = DateTime.UtcNow.AddMinutes(10)
        };
        db.ChiTietDonHangs.Add(new ChiTietDonHang
        {
            donHang = order, giaVe = fare, soLuong = 1, donGiaGoc = 8000, mienGiamMoiVe = 1000
        });
        await db.SaveChangesAsync();

        try
        {
            await service.thanhToanDonHang(new ThanhToanDonHangDto { donHangId = order.id });
            var ve = await db.Ves.AsNoTracking().SingleAsync(x => x.chiTietDonHang.donHangId == order.id);
            await test(db, service, crypto, ve, fare);
        }
        finally
        {
            await db.YeuCauHuyVes.Where(x => x.donHangId == order.id).ExecuteDeleteAsync();
            var phienTest = await db.NhatKyQuetVes.Where(x => x.ve.chiTietDonHang.donHangId == order.id)
                .Select(x => new { x.phienSoatVeId, x.thietBiSoatVeId }).SingleOrDefaultAsync();
            await db.LuotDis.Where(x => x.Ve.chiTietDonHang.donHangId == order.id).ExecuteDeleteAsync();
            await db.NhatKyQuetVes.Where(x => x.ve.chiTietDonHang.donHangId == order.id).ExecuteDeleteAsync();
            if (phienTest != null)
            {
                await db.PhienSoatVes.Where(x => x.id == phienTest.phienSoatVeId).ExecuteDeleteAsync();
                await db.ThietBiSoatVes.Where(x => x.id == phienTest.thietBiSoatVeId).ExecuteDeleteAsync();
            }
            await db.NhatKyThuHoiVes.Where(x => x.ve.chiTietDonHang.donHangId == order.id).ExecuteDeleteAsync();
            await db.Ves.Where(x => x.chiTietDonHang.donHangId == order.id).ExecuteDeleteAsync();
            await db.ThanhToans.Where(x => x.donHangId == order.id).ExecuteDeleteAsync();
            await db.ChiTietDonHangs.Where(x => x.donHangId == order.id).ExecuteDeleteAsync();
            await db.DonHangs.Where(x => x.id == order.id).ExecuteDeleteAsync();
            await db.GiaVes.Where(x => x.id == fare.id).ExecuteDeleteAsync();
        }
    }
}
