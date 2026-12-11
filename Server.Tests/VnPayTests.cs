using System.Web;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Server.Data;
using Server.Models;
using Server.Services;

namespace Server.Tests;

// Unit test thuan cho checksum VNPAY 2.1.0 (HMAC-SHA512).
public class VnPayChuKyUnitTests
{
    private const string BiMat = "SECRETKEYFORUNITTEST0123456789AB";
    private static readonly Dictionary<string, string> Mau = new()
    {
        ["vnp_Version"] = "2.1.0", ["vnp_TxnRef"] = "abc123", ["vnp_TmnCode"] = "TESTCODE",
        ["vnp_OrderInfo"] = "Thanh toan don hang SmartBus", ["vnp_Command"] = "pay", ["vnp_Amount"] = "1800000"
    };

    [Fact]
    public void TaoChuoiKy_SapXepTheoTenVaMaHoaKhoangTrangThanhDauCong() =>
        Assert.Equal("vnp_Amount=1800000&vnp_Command=pay&vnp_OrderInfo=Thanh+toan+don+hang+SmartBus&vnp_TmnCode=TESTCODE&vnp_TxnRef=abc123&vnp_Version=2.1.0",
            VnPayChuKy.TaoChuoiKy(Mau));

    [Fact] // gia tri ky duoc doi chieu bang trien khai doc lap (Python hmac + urllib.parse.quote_plus)
    public void Ky_KhopVectorTinhDocLap() =>
        Assert.Equal("c201567d27d3dd3131033984d9b4a770616e768975bb422ac605389d533e4906358e3dc3d3a305910cd294339427cd292350128499890c3caac1640d272afe8b",
            VnPayChuKy.Ky(VnPayChuKy.TaoChuoiKy(Mau), BiMat));

    [Fact]
    public void TaoChuoiKy_BoQuaSecureHashThamSoRongVaThamSoKhongPhaiVnp()
    {
        var p = new Dictionary<string, string>(Mau) { ["vnp_SecureHash"] = "x", ["vnp_SecureHashType"] = "HmacSHA512", ["vnp_BankCode"] = "", ["khac"] = "1" };
        Assert.Equal(VnPayChuKy.TaoChuoiKy(Mau), VnPayChuKy.TaoChuoiKy(p));
    }

    [Fact]
    public void KiemTra_ChuKyDungDuocChapNhanKhongPhanBietHoaThuong()
    {
        var p = new Dictionary<string, string>(Mau) { ["vnp_SecureHash"] = VnPayChuKy.Ky(VnPayChuKy.TaoChuoiKy(Mau), BiMat).ToUpperInvariant() };
        Assert.True(VnPayChuKy.KiemTra(p, BiMat));
    }

    [Theory]
    [InlineData("vnp_Amount", "1")]
    [InlineData("vnp_TxnRef", "khac")]
    [InlineData("vnp_ResponseCode", "00")]
    public void KiemTra_TuChoiKhiThamSoBiSuaHoacThem(string khoa, string giaTri)
    {
        var p = new Dictionary<string, string>(Mau) { ["vnp_SecureHash"] = VnPayChuKy.Ky(VnPayChuKy.TaoChuoiKy(Mau), BiMat) };
        p[khoa] = giaTri;
        Assert.False(VnPayChuKy.KiemTra(p, BiMat));
    }

    [Fact]
    public void KiemTra_TuChoiKhiSaiBiMatHoacThieuChuKy()
    {
        var p = new Dictionary<string, string>(Mau) { ["vnp_SecureHash"] = VnPayChuKy.Ky(VnPayChuKy.TaoChuoiKy(Mau), BiMat) };
        Assert.False(VnPayChuKy.KiemTra(p, "SAIBIMAT"));
        Assert.False(VnPayChuKy.KiemTra(Mau, BiMat));
    }
}

// Kiem thu tich hop luong VNPAY tren SQL Server that (cau hinh gia, khong goi mang).
public class VnPayIntegrationTests
{
    private sealed class CauHinhGia : ICauHinhVnPay
    {
        public Task<ThongTinVnPay> LayAsync() => Task.FromResult(new ThongTinVnPay("TESTCODE", "SECRETKEYFORUNITTEST0123456789AB",
            "https://sandbox.vnpaytest.vn/paymentv2/vpcpay.html", "https://example.test/api/ThanhToan/vnpay-return", "2.1.0"));
    }

    private static (SmartBusDbContext db, IConfiguration config) GetContext()
    {
        var project = Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "../../../../Server"));
        var config = new ConfigurationBuilder().SetBasePath(project).AddJsonFile("appsettings.json")
            .AddJsonFile("appsettings.Development.json", optional: true).AddUserSecrets(typeof(SmartBusDbContext).Assembly, optional: true).Build();
        return (new SmartBusDbContext(new DbContextOptionsBuilder<SmartBusDbContext>().UseSqlServer(config.GetConnectionString("DefaultConnection")).Options), config);
    }

    private static Dictionary<string, string> PhanTichUrl(string url) =>
        HttpUtility.ParseQueryString(new Uri(url).Query) is var q ? q.AllKeys.ToDictionary(k => k!, k => q[k]!) : new();

    private static Dictionary<string, string> TaoIpn(Dictionary<string, string> yeuCau, string ma = "00", string? soTien = null, string transNo = "14512345")
    {
        var p = new Dictionary<string, string>
        {
            ["vnp_TmnCode"] = yeuCau["vnp_TmnCode"], ["vnp_Amount"] = soTien ?? yeuCau["vnp_Amount"], ["vnp_BankCode"] = "NCB",
            ["vnp_OrderInfo"] = yeuCau["vnp_OrderInfo"], ["vnp_PayDate"] = "20261209210000", ["vnp_ResponseCode"] = ma,
            ["vnp_TransactionNo"] = transNo, ["vnp_TransactionStatus"] = ma, ["vnp_TxnRef"] = yeuCau["vnp_TxnRef"]
        };
        p["vnp_SecureHash"] = VnPayChuKy.Ky(VnPayChuKy.TaoChuoiKy(p), "SECRETKEYFORUNITTEST0123456789AB");
        return p;
    }

    private static async Task ChayVoiDonHang(Func<SmartBusDbContext, VnPayService, int, long, Task> test)
    {
        var (db, config) = GetContext();
        await using (db)
        {
            var userId = await db.NguoiDungs.Select(x => x.id).FirstAsync();
            var fare = await db.GiaVes.FirstAsync(x => x.trangThai && !x.nhomDoiTuong.canXacMinh && x.maLoaiVe == "VeLuot" && x.giaGoc - x.soTienMienGiam > 0);
            var ve = new VeService(db, new MatMaService(config), new SigningKeyService(config));
            var vnPay = new VnPayService(db, ve, new CauHinhGia());
            long donHangId = System.Text.Json.JsonSerializer.SerializeToElement((object)await ve.taoDonHang(new TaoDonHangDto { nguoiDungId = userId, giaVeId = fare.id, soLuong = 1, maYeuCau = Guid.NewGuid() }))
                .GetProperty("donHangId").GetInt64();
            try { await test(db, vnPay, userId, donHangId); }
            finally
            {
                db.ChangeTracker.Clear();
                var ttIds = await db.ThanhToans.Where(x => x.donHangId == donHangId).Select(x => x.id).ToListAsync();
                await db.SuKienThanhToans.Where(x => x.thanhToanId != null && ttIds.Contains(x.thanhToanId.Value)).ExecuteDeleteAsync();
                await db.Ves.Where(x => x.chiTietDonHang.donHangId == donHangId).ExecuteDeleteAsync();
                await db.ThanhToans.Where(x => x.donHangId == donHangId).ExecuteDeleteAsync();
                await db.ChiTietDonHangs.Where(x => x.donHangId == donHangId).ExecuteDeleteAsync();
                await db.DonHangs.Where(x => x.id == donHangId).ExecuteDeleteAsync();
            }
        }
    }

    [Fact]
    public async Task TaoUrl_KyDungVaGhiThanhToanKhoiTao() => await ChayVoiDonHang(async (db, vnPay, userId, donHangId) =>
    {
        var (url, maYeuCau, _) = await vnPay.TaoUrlThanhToanAsync(userId, donHangId, "10.0.0.1", DateTime.UtcNow);
        var p = PhanTichUrl(url);
        Assert.StartsWith("https://sandbox.vnpaytest.vn/paymentv2/vpcpay.html?", url);
        Assert.True(VnPayChuKy.KiemTra(p, "SECRETKEYFORUNITTEST0123456789AB"));
        Assert.Equal(maYeuCau.ToString("N"), p["vnp_TxnRef"]);
        var tt = await db.ThanhToans.AsNoTracking().SingleAsync(x => x.maYeuCau == maYeuCau);
        Assert.Equal(("VNPAY", "KhoiTao"), (tt.congThanhToan, tt.trangThai));
        Assert.Equal(((long)(tt.soTien * 100)).ToString(), p["vnp_Amount"]);
    });

    [Fact]
    public async Task TaoUrl_TuChoiDonCuaNguoiKhac() => await ChayVoiDonHang(async (_, vnPay, userId, donHangId) =>
        await Assert.ThrowsAsync<UnauthorizedAccessException>(() => vnPay.TaoUrlThanhToanAsync(userId + 100000, donHangId, "", DateTime.UtcNow)));

    [Fact]
    public async Task Ipn_ThanhCong_PhatHanhVe_VaGoiLaiTraVe02() => await ChayVoiDonHang(async (db, vnPay, userId, donHangId) =>
    {
        var (url, maYeuCau, _) = await vnPay.TaoUrlThanhToanAsync(userId, donHangId, "", DateTime.UtcNow);
        var ipn = TaoIpn(PhanTichUrl(url));
        Assert.Equal("00", (await vnPay.XuLyIpnAsync(ipn, DateTime.UtcNow)).RspCode);
        db.ChangeTracker.Clear();
        Assert.Equal("DaThanhToan", (await db.DonHangs.AsNoTracking().SingleAsync(x => x.id == donHangId)).trangThai);
        var tt = await db.ThanhToans.AsNoTracking().SingleAsync(x => x.maYeuCau == maYeuCau);
        Assert.Equal(("ThanhCong", "14512345"), (tt.trangThai, tt.maGiaoDichCong));
        Assert.Equal(1, await db.Ves.CountAsync(x => x.chiTietDonHang.donHangId == donHangId));
        Assert.Equal("02", (await vnPay.XuLyIpnAsync(ipn, DateTime.UtcNow)).RspCode);
        Assert.Equal(1, await db.Ves.CountAsync(x => x.chiTietDonHang.donHangId == donHangId));
    });

    [Fact]
    public async Task Ipn_ThatBai_GiuDonChoThanhToan() => await ChayVoiDonHang(async (db, vnPay, userId, donHangId) =>
    {
        var (url, maYeuCau, _) = await vnPay.TaoUrlThanhToanAsync(userId, donHangId, "", DateTime.UtcNow);
        Assert.Equal("00", (await vnPay.XuLyIpnAsync(TaoIpn(PhanTichUrl(url), ma: "24"), DateTime.UtcNow)).RspCode);
        db.ChangeTracker.Clear();
        Assert.Equal("ChoThanhToan", (await db.DonHangs.AsNoTracking().SingleAsync(x => x.id == donHangId)).trangThai);
        Assert.Equal("ThatBai", (await db.ThanhToans.AsNoTracking().SingleAsync(x => x.maYeuCau == maYeuCau)).trangThai);
        Assert.Equal(0, await db.Ves.CountAsync(x => x.chiTietDonHang.donHangId == donHangId));
    });

    [Fact]
    public async Task Ipn_TuChoiSaiSoTienSaiChuKyVaKhongTimThayDon() => await ChayVoiDonHang(async (db, vnPay, userId, donHangId) =>
    {
        var (url, _, _) = await vnPay.TaoUrlThanhToanAsync(userId, donHangId, "", DateTime.UtcNow);
        var yeuCau = PhanTichUrl(url);
        Assert.Equal("04", (await vnPay.XuLyIpnAsync(TaoIpn(yeuCau, soTien: "100"), DateTime.UtcNow)).RspCode);
        var saiChuKy = TaoIpn(yeuCau);
        saiChuKy["vnp_SecureHash"] = new string('0', 128);
        Assert.Equal("97", (await vnPay.XuLyIpnAsync(saiChuKy, DateTime.UtcNow)).RspCode);
        var khongCo = new Dictionary<string, string>(yeuCau) { ["vnp_TxnRef"] = Guid.NewGuid().ToString("N") };
        Assert.Equal("01", (await vnPay.XuLyIpnAsync(TaoIpn(khongCo), DateTime.UtcNow)).RspCode);
        db.ChangeTracker.Clear();
        Assert.Equal("ChoThanhToan", (await db.DonHangs.AsNoTracking().SingleAsync(x => x.id == donHangId)).trangThai);
        await db.SuKienThanhToans.Where(x => x.maSuKienCong.StartsWith("SAI_CHU_KY:") && x.noiDung.Contains(yeuCau["vnp_TxnRef"])).ExecuteDeleteAsync();
    });

    [Fact]
    public async Task TraVe_ChiBaoThanhCongKhiChuKyDungVaMa00() => await ChayVoiDonHang(async (_, vnPay, userId, donHangId) =>
    {
        var (url, _, _) = await vnPay.TaoUrlThanhToanAsync(userId, donHangId, "", DateTime.UtcNow);
        var ok = TaoIpn(PhanTichUrl(url));
        Assert.Equal((true, true, "14512345"), await vnPay.KiemTraTraVeAsync(ok));
        Assert.Equal((true, false, "14512345"), await vnPay.KiemTraTraVeAsync(TaoIpn(PhanTichUrl(url), ma: "24")));
        ok["vnp_Amount"] = "1";
        Assert.False((await vnPay.KiemTraTraVeAsync(ok)).chuKyHopLe);
    });
}
