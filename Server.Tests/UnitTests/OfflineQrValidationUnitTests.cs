using System.Security.Cryptography;
using System.Text;
using Microsoft.Extensions.Configuration;
using Server.Entities;
using Server.Services;

namespace Server.Tests.UnitTests;

// Unit test thuan cho OfflineQrValidationService.Check: moi ma ly do duoc kiem rieng.
public class OfflineQrValidationUnitTests : IDisposable
{
    private readonly ECDsa _khoa = ECDsa.Create(ECCurve.NamedCurves.nistP256);
    private readonly MatMaService _crypto;
    private readonly OfflineQrValidationService _checker;
    private readonly byte[] _biMat = RandomNumberGenerator.GetBytes(32);
    private readonly DateTime _now = DateTimeOffset.FromUnixTimeSeconds(1_800_000_015).UtcDateTime;
    private readonly Ve _ve;
    private readonly byte[] _chuKy;

    public OfflineQrValidationUnitTests()
    {
        var aes = RandomNumberGenerator.GetBytes(32);
        var config = new ConfigurationBuilder().AddInMemoryCollection(new Dictionary<string, string?> { ["Security:TotpEncryptionKey"] = Convert.ToBase64String(aes) }).Build();
        _crypto = new MatMaService(config);
        _checker = new OfflineQrValidationService(_crypto);
        var duLieu = Encoding.UTF8.GetBytes("{\"v\":1,\"lv\":\"VeLuot\"}");
        _chuKy = _khoa.SignData(duLieu, HashAlgorithmName.SHA256);
        _ve = new Ve
        {
            maVe = Guid.Parse("33333333-3333-3333-3333-333333333333"), tuyenXeId = 7,
            hieuLucTu = _now.AddHours(-1), hetHanLuc = _now.AddHours(1), chuKyTotpGiay = 30, soChuSoTotp = 8,
            duLieuDaKy = duLieu, biMatTotpMaHoa = _crypto.MaHoaAes(_biMat),
            khoaKySo = new KhoaKySo { khoaCongKhaiPem = _khoa.ExportSubjectPublicKeyInfoPem() }
        };
    }

    public void Dispose() => _khoa.Dispose();

    private string Otp(DateTime t) => _crypto.TinhMaTotp(_biMat, t);
    private string Qr(string? otp = null, string? chuKy = null, Guid? maVe = null) =>
        $"SMARTBUS:v1:{maVe ?? _ve.maVe}:{otp ?? Otp(_now)}:{chuKy ?? Convert.ToBase64String(_chuKy)}";

    [Fact]
    public void VeHopLe_TraVeHopLeVaBuocThoiGian()
    {
        var kq = _checker.Check(_ve, Qr(), _now, 7);
        Assert.True(kq.Valid);
        Assert.Equal("HOP_LE", kq.Reason);
        Assert.Equal(_crypto.TinhBuocThoiGian(_now), kq.TimeStep);
    }

    [Theory]
    [InlineData(-30)]
    [InlineData(30)]
    public void MaCuaBuocLienKe_VanHopLe(int lechGiay)
    {
        var kq = _checker.Check(_ve, Qr(Otp(_now.AddSeconds(lechGiay))), _now, 7);
        Assert.True(kq.Valid);
        Assert.Equal(_crypto.TinhBuocThoiGian(_now.AddSeconds(lechGiay)), kq.TimeStep);
    }

    [Theory]
    [InlineData(-60)]
    [InlineData(60)]
    [InlineData(-3600)]
    public void MaQuaCuaSo_BiTuChoiSaiTotp(int lechGiay) =>
        Assert.Equal("SAI_TOTP", _checker.Check(_ve, Qr(Otp(_now.AddSeconds(lechGiay))), _now, 7).Reason);

    [Fact]
    public void MaTotpSai_BiTuChoi()
    {
        var sai = Otp(_now) == "00000000" ? "11111111" : "00000000";
        Assert.Equal("SAI_TOTP", _checker.Check(_ve, Qr(sai), _now, 7).Reason);
    }

    [Theory]
    [InlineData("SMARTBUX:v1:{id}:12345678:AAAA")]
    [InlineData("SMARTBUS:v2:{id}:12345678:AAAA")]
    [InlineData("SMARTBUS:v1:{id}:12345678")]
    [InlineData("SMARTBUS:v1:{id}:12345678:AAAA:extra")]
    [InlineData("SMARTBUS:v1:khong-phai-guid:12345678:AAAA")]
    [InlineData("SMARTBUS:v1:{id}:1234567:AAAA")]
    [InlineData("SMARTBUS:v1:{id}:12a45678:AAAA")]
    [InlineData("")]
    public void SaiDinhDang_BiTuChoiQrKhongHopLe(string mau) =>
        Assert.Equal("QR_KHONG_HOP_LE", _checker.Check(_ve, mau.Replace("{id}", _ve.maVe.ToString()), _now, 7).Reason);

    [Fact]
    public void QrQuaDai_BiTuChoi() =>
        Assert.Equal("QR_KHONG_HOP_LE", _checker.Check(_ve, Qr() + new string('A', 4096), _now, 7).Reason);

    [Fact]
    public void MaVeTrongQrKhacVe_BiTuChoi() =>
        Assert.Equal("QR_KHONG_HOP_LE", _checker.Check(_ve, Qr(maVe: Guid.NewGuid()), _now, 7).Reason);

    [Theory]
    [InlineData(-2)]  // truoc hieuLucTu
    [InlineData(1)]   // dung thoi diem hetHanLuc
    [InlineData(5)]   // sau hetHanLuc
    public void NgoaiThoiHan_BiTuChoiVeHetHan(int lechGio)
    {
        var t = _now.AddHours(lechGio);
        Assert.Equal("VE_HET_HAN", _checker.Check(_ve, Qr(Otp(t)), t, 7).Reason);
    }

    [Fact]
    public void SaiTuyen_BiTuChoi() =>
        Assert.Equal("SAI_TUYEN", _checker.Check(_ve, Qr(), _now, 8).Reason);

    [Fact]
    public void VeKhongGanTuyen_DungDuocMoiTuyen()
    {
        _ve.tuyenXeId = null;
        Assert.True(_checker.Check(_ve, Qr(), _now, 999).Valid);
    }

    [Fact]
    public void ChuKyKhongPhaiBase64_BiTuChoiSaiChuKy() =>
        Assert.Equal("SAI_CHU_KY", _checker.Check(_ve, Qr(chuKy: "%%%"), _now, 7).Reason);

    [Fact]
    public void ChuKyBiSua_BiTuChoiSaiChuKy()
    {
        var sua = (byte[])_chuKy.Clone();
        sua[0] ^= 1;
        Assert.Equal("SAI_CHU_KY", _checker.Check(_ve, Qr(chuKy: Convert.ToBase64String(sua)), _now, 7).Reason);
    }

    [Fact]
    public void DuLieuVeBiSua_BiTuChoiSaiChuKy()
    {
        _ve.duLieuDaKy = Encoding.UTF8.GetBytes("{\"v\":1,\"lv\":\"VeThang\"}");
        Assert.Equal("SAI_CHU_KY", _checker.Check(_ve, Qr(), _now, 7).Reason);
    }
}
