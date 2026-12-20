using System.Text.Json;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Server.Data;
using Server.Models;
using Server.Services;

namespace Server.Tests;

public class PassengerAccountTests
{
    [Fact]
    public async Task PassengerCanEditOwnProfileAndTrackPriorityApplications()
    {
        var server = Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "../../../../Server"));
        var config = new ConfigurationBuilder().SetBasePath(server).AddJsonFile("appsettings.json")
            .AddJsonFile("appsettings.Development.json", optional: true).AddUserSecrets(typeof(SmartBusDbContext).Assembly, optional: true).Build();
        var options = new DbContextOptionsBuilder<SmartBusDbContext>().UseSqlServer(config.GetConnectionString("DefaultConnection")).Options;
        await using var db = new SmartBusDbContext(options);
        var email = $"account-{Guid.NewGuid():N}@example.invalid";
        var service = new XacThucService(db, config);
        int userId = 0;
        try
        {
            await service.dangKy(new DangKyDto { hoTen = "Test user", email = email, matKhau = "test1234" });
            var user = await db.NguoiDungs.SingleAsync(x => x.email == email);
            userId = user.id;
            Assert.NotEqual(Convert.ToBase64String(System.Security.Cryptography.SHA256.HashData(System.Text.Encoding.UTF8.GetBytes("test1234SmartBusSalt2026"))), user.matKhauBam);
            Assert.NotNull(await service.dangNhap(new DangNhapDto { taiKhoan = email, matKhau = "test1234" }));
            user.matKhauBam = Convert.ToBase64String(System.Security.Cryptography.SHA256.HashData(System.Text.Encoding.UTF8.GetBytes("test1234SmartBusSalt2026")));
            await db.SaveChangesAsync();
            Assert.NotNull(await service.dangNhap(new DangNhapDto { taiKhoan = email, matKhau = "test1234" }));
            Assert.NotEqual(Convert.ToBase64String(System.Security.Cryptography.SHA256.HashData(System.Text.Encoding.UTF8.GetBytes("test1234SmartBusSalt2026"))), user.matKhauBam);
            await service.capNhatThongTin(userId, new CapNhatCaNhanDto { hoTen = "Tên mới", email = email, soDienThoai = "0901234567" });
            Assert.Equal("Tên mới", (await db.NguoiDungs.FindAsync(userId))!.hoTen);
            var priority = await db.NhomDoiTuongs.FirstAsync(x => x.canXacMinh && x.trangThai);
            var request = new HoSoUuTienDto { nguoiDungId = userId, nhomDoiTuongId = priority.id, duongDanMinhChung = "https://example.com/proof", hieuLucTu = DateTime.UtcNow.Date, hieuLucDen = DateTime.UtcNow.Date.AddYears(1) };
            await service.nopHoSoUuTien(request);
            await Assert.ThrowsAsync<InvalidOperationException>(async () => await service.nopHoSoUuTien(request));
            var profiles = JsonSerializer.SerializeToElement(await service.layHoSoCuaToi(userId));
            Assert.Equal("ChoDuyet", profiles[0].GetProperty("trangThai").GetString());
            var profile = await db.HoSoUuTiens.SingleAsync(x => x.nguoiDungId == userId);
            profile.trangThai = "DaDuyet"; profile.nguoiDuyetId = userId; profile.ngayDuyet = DateTime.UtcNow;
            profile.hieuLucTu = DateOnly.FromDateTime(DateTime.UtcNow.AddDays(1));
            await db.SaveChangesAsync();
            var fare = await db.GiaVes.FirstAsync(x => x.nhomDoiTuongId == priority.id && x.trangThai);
            var tickets = new VeService(db, new MatMaService(config), new SigningKeyService(config));
            await Assert.ThrowsAsync<Exception>(async () => await tickets.taoDonHang(new TaoDonHangDto { nguoiDungId = userId, giaVeId = fare.id, soLuong = 1 }));
        }
        finally
        {
            if (userId != 0) { await db.HoSoUuTiens.Where(x => x.nguoiDungId == userId).ExecuteDeleteAsync(); await db.NguoiDungs.Where(x => x.id == userId).ExecuteDeleteAsync(); }
        }
    }

    [Fact]
    public async Task PendingPriorityApplicationProofCanBeReplacedByOwnerOnly()
    {
        var server = Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "../../../../Server"));
        var config = new ConfigurationBuilder().SetBasePath(server).AddJsonFile("appsettings.json")
            .AddJsonFile("appsettings.Development.json", optional: true).AddUserSecrets(typeof(SmartBusDbContext).Assembly, optional: true).Build();
        var options = new DbContextOptionsBuilder<SmartBusDbContext>().UseSqlServer(config.GetConnectionString("DefaultConnection")).Options;
        await using var db = new SmartBusDbContext(options);
        var service = new XacThucService(db, config);
        var email = $"replace-proof-{Guid.NewGuid():N}@example.invalid";
        int userId = 0;
        try
        {
            await service.dangKy(new DangKyDto { hoTen = "Test thay minh chung", email = email, matKhau = "test1234" });
            userId = (await db.NguoiDungs.SingleAsync(x => x.email == email)).id;
            var priority = await db.NhomDoiTuongs.FirstAsync(x => x.canXacMinh && x.trangThai);
            await service.nopHoSoUuTien(new HoSoUuTienDto { nguoiDungId = userId, nhomDoiTuongId = priority.id, duongDanMinhChung = "https://example.com/old", hieuLucTu = DateTime.UtcNow.Date, hieuLucDen = DateTime.UtcNow.Date.AddYears(1) });
            var hoSoId = (await db.HoSoUuTiens.SingleAsync(x => x.nguoiDungId == userId)).id;

            await service.thayMinhChungHoSo(userId, hoSoId, "https://example.com/new");
            db.ChangeTracker.Clear();
            var hoSo = await db.HoSoUuTiens.AsNoTracking().SingleAsync(x => x.id == hoSoId);
            Assert.Equal("https://example.com/new", hoSo.duongDanMinhChung);
            Assert.Equal("ChoDuyet", hoSo.trangThai);

            var otherUser = await db.NguoiDungs.Where(x => x.id != userId).Select(x => x.id).FirstAsync();
            await Assert.ThrowsAsync<UnauthorizedAccessException>(async () => await service.thayMinhChungHoSo(otherUser, hoSoId, "https://example.com/hack"));

            await db.HoSoUuTiens.Where(x => x.id == hoSoId).ExecuteUpdateAsync(x => x.SetProperty(h => h.trangThai, "DaDuyet").SetProperty(h => h.nguoiDuyetId, userId).SetProperty(h => h.ngayDuyet, DateTime.UtcNow));
            db.ChangeTracker.Clear();
            await Assert.ThrowsAsync<InvalidOperationException>(async () => await service.thayMinhChungHoSo(userId, hoSoId, "https://example.com/late"));
        }
        finally
        {
            if (userId != 0) { await db.HoSoUuTiens.Where(x => x.nguoiDungId == userId).ExecuteDeleteAsync(); await db.NguoiDungs.Where(x => x.id == userId).ExecuteDeleteAsync(); }
        }
    }

    [Fact]
    public async Task EveryProvinceHasWardsAndWardsBelongToProvince()
    {
        var server = Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "../../../../Server"));
        var config = new ConfigurationBuilder().SetBasePath(server).AddJsonFile("appsettings.json")
            .AddJsonFile("appsettings.Development.json", optional: true).AddUserSecrets(typeof(SmartBusDbContext).Assembly, optional: true).Build();
        var options = new DbContextOptionsBuilder<SmartBusDbContext>().UseSqlServer(config.GetConnectionString("DefaultConnection")).Options;
        await using var db = new SmartBusDbContext(options);
        var service = new XacThucService(db, config);

        var provinces = await db.TinhThanhs.Select(x => x.ma).ToListAsync();
        Assert.Equal(34, provinces.Count);
        foreach (var ma in provinces)
        {
            var wards = JsonSerializer.SerializeToElement((object)await service.layPhuongXa(ma));
            Assert.True(wards.GetArrayLength() > 0, $"Tỉnh {ma} chưa có phường/xã");
        }
        Assert.Equal(168, JsonSerializer.SerializeToElement((object)await service.layPhuongXa(79)).GetArrayLength());
        Assert.Equal(3319, await db.PhuongXas.CountAsync());
    }
}
