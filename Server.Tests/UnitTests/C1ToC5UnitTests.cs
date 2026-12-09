using Microsoft.Extensions.Configuration;
using Server.Services;
using Xunit;

namespace Server.Tests.UnitTests;

public class C1ToC5UnitTests
{
    private static MatMaService TaoMatMa()
    {
        var key = Convert.ToBase64String(Enumerable.Range(1, 32).Select(i => (byte)i).ToArray());
        var cfg = new ConfigurationBuilder()
            .AddInMemoryCollection(new Dictionary<string, string?>
            {
                ["Security:TotpEncryptionKey"] = key,
                ["Security:TotpMasterKey"] = key,
            })
            .Build();
        return new MatMaService(cfg);
    }

    [Fact]
    public void C4_MaHoaVaGiaiMaCccd_KhuHoiChinhXacVaNgauNhienNonce()
    {
        var crypto = TaoMatMa();
        var cccd = "079204001234";

        var enc1 = crypto.MaHoaChuoiAes(cccd);
        var enc2 = crypto.MaHoaChuoiAes(cccd);

        Assert.NotNull(enc1);
        Assert.NotNull(enc2);
        Assert.NotEqual(enc1, enc2); // Nonce ngau nhien moi lan ma hoa
        Assert.Equal(cccd, crypto.GiaiMaChuoiAes(enc1));
        Assert.Equal(cccd, crypto.GiaiMaChuoiAes(enc2));
        Assert.Null(crypto.MaHoaChuoiAes("   "));
        Assert.Null(crypto.GiaiMaChuoiAes(null));
    }

    [Fact]
    public void C4_BamTraCuuCccd_OnDinhVaPhanBietGiaTri()
    {
        var crypto = TaoMatMa();
        var h1 = crypto.BamTraCuu("079204001234");
        var h2 = crypto.BamTraCuu("  079204001234  ");
        var h3 = crypto.BamTraCuu("079204009999");

        Assert.Equal(32, h1.Length);
        Assert.Equal(h1, h2);
        Assert.NotEqual(h1, h3);
    }

    [Fact]
    public void C5_CheSoCccdVaSdt_CheDungDinhDang()
    {
        Assert.Equal("079*****1234", SoatVeService.CheSo("079204001234", 3, 4));
        Assert.Equal("090*****01", SoatVeService.CheSo("0900000001", 3, 2));
    }
}
