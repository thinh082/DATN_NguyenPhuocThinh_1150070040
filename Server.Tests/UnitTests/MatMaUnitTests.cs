using System.Security.Cryptography;
using System.Text;
using Server.Services;

namespace Server.Tests.UnitTests;

// Unit test thuan (khong dung CSDL) cho MatMaService: TOTP, ECDSA, AES-256-GCM, HKDF.
public class MatMaUnitTests
{
    private static readonly MatMaService Svc = new();
    private static readonly byte[] SeedRfc = Encoding.ASCII.GetBytes("12345678901234567890123456789012");
    private static DateTime Unix(long giay) => DateTimeOffset.FromUnixTimeSeconds(giay).UtcDateTime;

    [Theory] // RFC 6238 Phu luc B, HMAC-SHA256, 8 chu so, chu ky 30 giay
    [InlineData(59L, "46119246")]
    [InlineData(1111111109L, "68084774")]
    [InlineData(1111111111L, "67062674")]
    [InlineData(1234567890L, "91819424")]
    [InlineData(2000000000L, "90698825")]
    [InlineData(20000000000L, "77737706")]
    public void TinhMaTotp_KhopVectorRfc6238(long giay, string maMongDoi) =>
        Assert.Equal(maMongDoi, Svc.TinhMaTotp(SeedRfc, Unix(giay)));

    [Theory]
    [InlineData(0L, 0L)]
    [InlineData(29L, 0L)]
    [InlineData(30L, 1L)]
    [InlineData(59L, 1L)]
    [InlineData(60L, 2L)]
    public void TinhBuocThoiGian_ChiaTheoChuKy30Giay(long giay, long buoc) =>
        Assert.Equal(buoc, Svc.TinhBuocThoiGian(Unix(giay)));

    [Theory]
    [InlineData(0L, 30)]
    [InlineData(1L, 29)]
    [InlineData(29L, 1)]
    [InlineData(45L, 15)]
    public void TinhSoGiayConLai_DemNguocDenChuKyKe(long giay, int conLai) =>
        Assert.Equal(conLai, Svc.TinhSoGiayConLai(Unix(giay)));

    [Theory] // cua so dung sai 1 buoc: chap nhan T-1, T, T+1; tu choi T-2, T+2
    [InlineData(-60, false)]
    [InlineData(-30, true)]
    [InlineData(0, true)]
    [InlineData(30, true)]
    [InlineData(60, false)]
    public void XacThucMaTotp_ChiChapNhanCuaSoMotBuoc(int lechGiay, bool hopLe)
    {
        var goc = Unix(1_800_000_015);
        var ma = Svc.TinhMaTotp(SeedRfc, goc.AddSeconds(lechGiay));
        Assert.Equal(hopLe, Svc.XacThucMaTotp(SeedRfc, ma, goc));
    }

    [Theory]
    [InlineData("00000000")]
    [InlineData("1234567")]
    [InlineData("")]
    public void XacThucMaTotp_TuChoiMaSaiHoacSaiDoDai(string ma)
    {
        var t = Unix(1_800_000_015);
        Assume(Svc.TinhMaTotp(SeedRfc, t) != ma);
        Assert.False(Svc.XacThucMaTotp(SeedRfc, ma, t));
    }

    [Fact]
    public void XacThucMaTotp_TuChoiMaCuaBiMatKhac()
    {
        var t = Unix(1_800_000_015);
        var biMatKhac = Encoding.ASCII.GetBytes("abcdefghijabcdefghijabcdefghij12");
        var ma = Svc.TinhMaTotp(biMatKhac, t);
        Assert.True(Svc.XacThucMaTotp(biMatKhac, ma, t));
        Assert.False(Svc.XacThucMaTotp(SeedRfc, ma, t));
    }

    [Fact]
    public void TinhMaTotp_LuonDu8ChuSo()
    {
        for (var i = 0; i < 200; i++)
            Assert.Matches("^[0-9]{8}$", Svc.TinhMaTotp(RandomNumberGenerator.GetBytes(32), Unix(1_700_000_000 + i * 30)));
    }

    [Fact]
    public void KySoEcdsa_ChuKyHopLeDuocChapNhan()
    {
        using var k = ECDsa.Create(ECCurve.NamedCurves.nistP256);
        var (duLieu, chuKy) = Svc.KySoDuLieu("{\"mv\":\"ve-1\"}", k);
        Assert.Equal(64, chuKy.Length);
        Assert.True(Svc.XacThucChuKy(duLieu, chuKy, k.ExportSubjectPublicKeyInfoPem()));
    }

    [Fact]
    public void KySoEcdsa_TuChoiKhiDuLieuBiSua()
    {
        using var k = ECDsa.Create(ECCurve.NamedCurves.nistP256);
        var (duLieu, chuKy) = Svc.KySoDuLieu("{\"lv\":\"VeLuot\"}", k);
        var sua = Encoding.UTF8.GetBytes("{\"lv\":\"VeThang\"}");
        Assert.NotEqual(duLieu, sua);
        Assert.False(Svc.XacThucChuKy(sua, chuKy, k.ExportSubjectPublicKeyInfoPem()));
    }

    [Fact]
    public void KySoEcdsa_TuChoiKhiChuKyBiSua()
    {
        using var k = ECDsa.Create(ECCurve.NamedCurves.nistP256);
        var (duLieu, chuKy) = Svc.KySoDuLieu("ve", k);
        chuKy[10] ^= 0x01;
        Assert.False(Svc.XacThucChuKy(duLieu, chuKy, k.ExportSubjectPublicKeyInfoPem()));
    }

    [Fact]
    public void KySoEcdsa_TuChoiKhiDungKhoaCongKhaiKhac()
    {
        using var k = ECDsa.Create(ECCurve.NamedCurves.nistP256);
        using var khac = ECDsa.Create(ECCurve.NamedCurves.nistP256);
        var (duLieu, chuKy) = Svc.KySoDuLieu("ve", k);
        Assert.False(Svc.XacThucChuKy(duLieu, chuKy, khac.ExportSubjectPublicKeyInfoPem()));
    }

    [Fact]
    public void KySoEcdsa_KhoaCongKhaiHongTraVeFalseKhongNemLoi() =>
        Assert.False(Svc.XacThucChuKy(new byte[] { 1 }, new byte[64], "-----BEGIN PUBLIC KEY-----\nAAAA\n-----END PUBLIC KEY-----"));

    [Fact]
    public void AesGcm_MaHoaVaGiaiMaKhoiPhucDungDuLieu()
    {
        var key = RandomNumberGenerator.GetBytes(32);
        var goc = Encoding.UTF8.GetBytes("0123456789");
        var ma = Svc.MaHoaAes(goc, key);
        Assert.Equal(12 + 16 + goc.Length, ma.Length);
        Assert.Equal(goc, Svc.GiaiMaAes(ma, key));
    }

    [Fact]
    public void AesGcm_GiaiMaBangKhoaKhacBiTuChoi()
    {
        var ma = Svc.MaHoaAes(new byte[16], RandomNumberGenerator.GetBytes(32));
        Assert.ThrowsAny<CryptographicException>(() => Svc.GiaiMaAes(ma, RandomNumberGenerator.GetBytes(32)));
    }

    [Theory]
    [InlineData(16)]
    [InlineData(31)]
    [InlineData(33)]
    public void AesGcm_TuChoiKhoaKhong32Byte(int doDai) =>
        Assert.ThrowsAny<CryptographicException>(() => Svc.MaHoaAes(new byte[4], new byte[doDai]));

    [Fact]
    public void AesGcm_TuChoiBanMaQuaNgan() =>
        Assert.ThrowsAny<CryptographicException>(() => Svc.GiaiMaAes(new byte[27], RandomNumberGenerator.GetBytes(32)));

    [Fact]
    public void Hkdf_TuChoiKhoaGocKhong32Byte() =>
        Assert.ThrowsAny<CryptographicException>(() => Svc.PhaiSinhBiMatTotp(Guid.NewGuid(), new byte[16], new byte[16]));

    private static void Assume(bool dieuKien) => Assert.True(dieuKien, "Du lieu kiem thu trung ma hop le ngau nhien.");
}
