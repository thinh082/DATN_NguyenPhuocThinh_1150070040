using System;
using System.IO;
using System.Linq;
using System.Text.Json;
using System.Threading.Tasks;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Server.Data;
using Server.Models;
using Server.Services;
using Xunit;

namespace Server.Tests;

// Can chay Server/Database/10_gia_ve_theo_chang.sql truoc (du lieu moc va muc gia).
public class GiaVeTheoChangTests
{
    private static (SmartBusDbContext db, IConfiguration config) GetContext()
    {
        var project = Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "../../../../Server"));
        var config = new ConfigurationBuilder().SetBasePath(project)
            .AddJsonFile("appsettings.json")
            .AddJsonFile("appsettings.Development.json", optional: true)
            .AddUserSecrets(typeof(SmartBusDbContext).Assembly, optional: true)
            .Build();
        var options = new DbContextOptionsBuilder<SmartBusDbContext>()
            .UseSqlServer(config.GetConnectionString("DefaultConnection")).Options;
        return (new SmartBusDbContext(options), config);
    }

    private static async Task<(int giaVeId, int loTrinhDi, int loTrinhVe)> TimTuyen(SmartBusDbContext db, string maTuyen = "62-8")
    {
        var tuyenId = await db.TuyenXes.Where(x => x.maTuyen == maTuyen).Select(x => x.id).SingleAsync();
        var giaVeId = await db.GiaVes.Where(x => x.tuyenXeId == tuyenId && x.maLoaiVe == "VeLuot" && x.trangThai && !x.nhomDoiTuong.canXacMinh)
            .Select(x => x.id).FirstAsync();
        var loTrinh = await db.LoTrinhs.Where(x => x.tuyenXeId == tuyenId).OrderByDescending(x => x.phienBan).ToListAsync();
        return (giaVeId, loTrinh.First(x => x.chieu == "Di").id, loTrinh.First(x => x.chieu == "Ve").id);
    }

    [Theory]
    [InlineData("62-8", 1, 2, 1, 8000)]
    [InlineData("62-8", 1, 4, 2, 12000)]
    [InlineData("62-8", 1, 11, 3, 18000)]
    [InlineData("70-2", 2, 3, 1, 10000)]
    [InlineData("70-2", 2, 6, 3, 30000)]
    [InlineData("70-2", 1, 8, 5, 40000)]
    public async Task TinhGiaChang_ApDungDungMucTheoSoVung(string maTuyen, short tu, short den, byte soVung, decimal giaMongDoi)
    {
        var (db, config) = GetContext();
        await using (db)
        {
            var (giaVeId, loTrinhDi, _) = await TimTuyen(db, maTuyen);
            var service = new VeService(db, new MatMaService(config), new SigningKeyService(config));
            var gia = await service.tinhGiaChang(giaVeId, loTrinhDi, tu, den);
            Assert.Equal(soVung, gia.soVungDiQua);
            Assert.Equal(giaMongDoi, gia.giaGoc);
            Assert.Equal(gia.giaGoc - gia.soTienMienGiam, gia.giaThucThu);
        }
    }

    [Theory]
    [InlineData("62-8", 3)]
    [InlineData("70-2", 5)]
    [InlineData("60-2", 5)]
    public async Task LayMocChang_DungCongThucVungTheoThuTu(string maTuyen, int soMuc)
    {
        var (db, config) = GetContext();
        await using (db)
        {
            var (giaVeId, _, _) = await TimTuyen(db, maTuyen);
            var tuyenId = await db.GiaVes.Where(x => x.id == giaVeId).Select(x => x.tuyenXeId!.Value).SingleAsync();
            var service = new VeService(db, new MatMaService(config), new SigningKeyService(config));
            var ketQua = JsonSerializer.SerializeToElement((object)await service.layMocChang(tuyenId));
            Assert.Equal(soMuc, ketQua.GetProperty("mucGia").GetArrayLength());
            var loTrinhs = ketQua.GetProperty("loTrinhs");
            Assert.Equal(2, loTrinhs.GetArrayLength());
            foreach (var loTrinh in loTrinhs.EnumerateArray())
            {
                var moc = loTrinh.GetProperty("moc");
                int soMoc = moc.GetArrayLength();
                Assert.True(soMoc >= 2);
                Assert.Equal(1, moc[0].GetProperty("vung").GetInt32());
                Assert.Equal(soMuc, moc[soMoc - 1].GetProperty("vung").GetInt32());
                for (int i = 0; i < soMoc; i++)
                    Assert.Equal(1 + (int)Math.Floor(i * (soMuc - 1m) / (soMoc - 1) + 0.5m),
                        moc[i].GetProperty("vung").GetInt32());
            }
        }
    }

    [Fact]
    public async Task TinhGiaChang_TuChoiTramXuongTruocTramLen_VaLoTrinhKhacTuyen()
    {
        var (db, config) = GetContext();
        await using (db)
        {
            var (giaVeId, loTrinhDi, _) = await TimTuyen(db);
            var service = new VeService(db, new MatMaService(config), new SigningKeyService(config));
            await Assert.ThrowsAsync<ArgumentException>(() => service.tinhGiaChang(giaVeId, loTrinhDi, 3, 3));
            await Assert.ThrowsAsync<ArgumentException>(() => service.tinhGiaChang(giaVeId, loTrinhDi, 4, 2));
            await Assert.ThrowsAsync<ArgumentException>(() => service.tinhGiaChang(giaVeId, loTrinhDi, 1, 99));

            var tuyenId = await db.GiaVes.Where(x => x.id == giaVeId).Select(x => x.tuyenXeId).SingleAsync();
            var loTrinhKhac = await db.LoTrinhs.Where(x => x.tuyenXeId != tuyenId).Select(x => x.id).FirstAsync();
            await Assert.ThrowsAsync<ArgumentException>(() => service.tinhGiaChang(giaVeId, loTrinhKhac, 1, 2));
        }
    }

    [Fact]
    public async Task TaoDonHang_TheoChang_MayChuTuTinhGia_LuuChang_VaChongLapTheoChang()
    {
        var (db, config) = GetContext();
        long? donHangId = null;
        await using (db)
        {
            var (giaVeId, _, loTrinhVe) = await TimTuyen(db);
            var userId = await db.NguoiDungs.Select(x => x.id).FirstAsync();
            var service = new VeService(db, new MatMaService(config), new SigningKeyService(config));
            var maYeuCau = Guid.NewGuid();
            try
            {
                var kq = JsonSerializer.SerializeToElement((object)await service.taoDonHang(new TaoDonHangDto
                {
                    nguoiDungId = userId, giaVeId = giaVeId, soLuong = 1, maYeuCau = maYeuCau,
                    loTrinhId = loTrinhVe, tuThuTu = 1, denThuTu = 2
                }));
                donHangId = kq.GetProperty("donHangId").GetInt64();
                Assert.Equal(8000m, kq.GetProperty("tongGiaGoc").GetDecimal());
                Assert.Equal("ChoThanhToan", kq.GetProperty("trangThai").GetString());

                var chiTiet = await db.ChiTietDonHangs.AsNoTracking().SingleAsync(x => x.donHangId == donHangId);
                Assert.Equal(loTrinhVe, chiTiet.loTrinhId);
                Assert.Equal((short)1, chiTiet.tuThuTu);
                Assert.Equal((short)2, chiTiet.denThuTu);
                Assert.Equal((byte)1, chiTiet.soVungDiQua);
                Assert.Equal("Bến xe khách Long An", chiTiet.tenTramLen);

                var lapLai = JsonSerializer.SerializeToElement((object)await service.taoDonHang(new TaoDonHangDto
                {
                    nguoiDungId = userId, giaVeId = giaVeId, soLuong = 1, maYeuCau = maYeuCau,
                    loTrinhId = loTrinhVe, tuThuTu = 1, denThuTu = 2
                }));
                Assert.Equal(donHangId, lapLai.GetProperty("donHangId").GetInt64());
                Assert.False(await db.Ves.AnyAsync(x => x.chiTietDonHang.donHangId == donHangId));

                await Assert.ThrowsAsync<InvalidOperationException>(() => service.taoDonHang(new TaoDonHangDto
                {
                    nguoiDungId = userId, giaVeId = giaVeId, soLuong = 1, maYeuCau = maYeuCau,
                    loTrinhId = loTrinhVe, tuThuTu = 1, denThuTu = 5
                }));
                await Assert.ThrowsAsync<ArgumentException>(() => service.taoDonHang(new TaoDonHangDto
                {
                    nguoiDungId = userId, giaVeId = giaVeId, soLuong = 1, maYeuCau = Guid.NewGuid(), loTrinhId = loTrinhVe, tuThuTu = 1
                }));
            }
            finally
            {
                if (donHangId.HasValue)
                {
                    await db.ChiTietDonHangs.Where(x => x.donHangId == donHangId.Value).ExecuteDeleteAsync();
                    await db.DonHangs.Where(x => x.id == donHangId.Value).ExecuteDeleteAsync();
                }
            }
        }
    }
}
