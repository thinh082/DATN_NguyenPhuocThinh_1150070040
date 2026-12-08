using Server.Entities;
using Server.Services;

namespace Server.Tests.UnitTests;

// Unit test thuan cho cong thuc gia vung.
public class GiaVungUnitTests
{
    [Theory] // 61-3 chieu Ve: 9 moc, 3 muc gia
    [InlineData(1, 9, 3, 1)]
    [InlineData(2, 9, 3, 1)]
    [InlineData(3, 9, 3, 2)]
    [InlineData(4, 9, 3, 2)]
    [InlineData(6, 9, 3, 2)]
    [InlineData(7, 9, 3, 3)]
    [InlineData(9, 9, 3, 3)]
    [InlineData(1, 4, 5, 1)]  // 60-2: 4 moc, 5 muc -> vung 1, 2, 4, 5
    [InlineData(2, 4, 5, 2)]
    [InlineData(3, 4, 5, 4)]
    [InlineData(4, 4, 5, 5)]
    [InlineData(1, 1, 3, 1)]  // chi 1 moc
    [InlineData(5, 10, 1, 1)] // tuyen 1 muc gia
    public void TinhVung_ChiaDeuTheoThuTuMoc(int thuTu, int soMoc, int soMuc, int vung) =>
        Assert.Equal(vung, GiaVung.TinhVung(thuTu, soMoc, soMuc));

    [Theory]
    [InlineData(5, 3)]
    [InlineData(12, 4)]
    [InlineData(24, 4)]
    public void TinhVung_MocDauVung1MocCuoiVungN(int soMoc, int soMuc)
    {
        Assert.Equal(1, GiaVung.TinhVung(1, soMoc, soMuc));
        Assert.Equal(soMuc, GiaVung.TinhVung(soMoc, soMoc, soMuc));
        for (var i = 2; i <= soMoc; i++)
            Assert.True(GiaVung.TinhVung(i, soMoc, soMuc) >= GiaVung.TinhVung(i - 1, soMoc, soMuc));
    }

    [Theory]
    [InlineData(0, 9, 3)]
    [InlineData(10, 9, 3)]
    [InlineData(1, 9, 0)]
    public void TinhVung_TuChoiThamSoNgoaiPhamVi(int thuTu, int soMoc, int soMuc) =>
        Assert.Throws<ArgumentOutOfRangeException>(() => GiaVung.TinhVung(thuTu, soMoc, soMuc));

    [Theory]
    [InlineData(1, 1, 1)] // cung vung -> muc thap nhat
    [InlineData(2, 2, 1)]
    [InlineData(1, 2, 2)] // vi du Thu Dau Mot -> Nguyen Van Tiet: muc 2
    [InlineData(2, 3, 2)]
    [InlineData(1, 3, 3)] // suot tuyen -> muc cao nhat
    public void TinhBac_BangVungXuongTruVungLenCong1(int vungLen, int vungXuong, int bac) =>
        Assert.Equal(bac, GiaVung.TinhBac(vungLen, vungXuong));

    [Theory]
    [InlineData(12000, 18000, 0, 0)]
    [InlineData(12000, 18000, 9000, 6000)] // mien giam 50% toan tuyen -> 50% gia chang
    [InlineData(8000, 18000, 18000, 8000)] // mien 100%
    [InlineData(10000, 30000, 1000, 333)]  // lam tron dong
    [InlineData(5000, 0, 0, 0)]            // bieu gia 0d
    public void TinhMienGiam_TheoTyLeBieuGiaToanTuyen(int giaChang, int giaToanTuyen, int mienToanTuyen, int mongDoi) =>
        Assert.Equal((decimal)mongDoi, GiaVung.TinhMienGiam(giaChang, giaToanTuyen, mienToanTuyen));
}

// Unit test thuan cho dieu kien huy ve va so tien hoan.
public class HuyVeUnitTests
{
    private static readonly DateTime Now = new(2026, 12, 8, 3, 0, 0, DateTimeKind.Utc);

    private static Ve TaoVe(decimal donGia = 18000, decimal mienGiam = 0, decimal? phanTram = 90, int phatHanhTruocPhut = 5,
        string trangThai = "HoatDong", int hetHanSauGio = 24) => new()
    {
        trangThai = trangThai,
        ngayPhatHanh = Now.AddMinutes(-phatHanhTruocPhut),
        hetHanLuc = Now.AddHours(hetHanSauGio),
        chiTietDonHang = new ChiTietDonHang { donGiaGoc = donGia, mienGiamMoiVe = mienGiam, giaVe = new GiaVe { phanTramHoan = phanTram } }
    };

    [Fact]
    public void HopLe_Hoan90PhanTramSoTienThucTra()
    {
        var kq = VeService.tinhDieuKienHuy(TaoVe(), false, Now);
        Assert.True(kq.coTheHuy);
        Assert.Null(kq.lyDo);
        Assert.Equal(18000m, kq.soTienVe);
        Assert.Equal(16200m, kq.soTienHoan);
        Assert.Equal(Now.AddMinutes(10), kq.hanHuyLuc);
    }

    [Fact]
    public void TinhTrenSoTienSauMienGiam()
    {
        var kq = VeService.tinhDieuKienHuy(TaoVe(donGia: 12000, mienGiam: 6000), false, Now);
        Assert.Equal(6000m, kq.soTienVe);
        Assert.Equal(5400m, kq.soTienHoan);
    }

    [Theory]
    [InlineData(0, true)]
    [InlineData(14, true)]
    [InlineData(15, false)] // dung moc 15 phut -> het han huy
    [InlineData(16, false)]
    [InlineData(120, false)]
    public void MocThoiGian15Phut(int phutSauPhatHanh, bool coTheHuy)
    {
        var kq = VeService.tinhDieuKienHuy(TaoVe(phatHanhTruocPhut: phutSauPhatHanh), false, Now);
        Assert.Equal(coTheHuy, kq.coTheHuy);
        if (!coTheHuy) Assert.Equal("Đã hết thời hạn hủy vé.", kq.lyDo);
    }

    [Fact]
    public void VeDaCoLuotDi_KhongDuocHuy() =>
        Assert.Equal("Vé đã có lượt đi hợp lệ.", VeService.tinhDieuKienHuy(TaoVe(), true, Now).lyDo);

    [Fact]
    public void BieuGiaKhongChoHuy_PhanTramNull() =>
        Assert.Equal("Biểu giá này không cho phép hủy.", VeService.tinhDieuKienHuy(TaoVe(phanTram: null), false, Now).lyDo);

    [Fact]
    public void VeThucTra0d_KhongDuocHuy() =>
        Assert.Equal("Vé có giá thực trả 0đ không được hủy.", VeService.tinhDieuKienHuy(TaoVe(donGia: 8000, mienGiam: 8000), false, Now).lyDo);

    [Theory]
    [InlineData("ThuHoi")]
    [InlineData("TamKhoa")]
    public void VeKhongHoatDong_KhongDuocHuy(string trangThai) =>
        Assert.Equal("Vé không còn hoạt động.", VeService.tinhDieuKienHuy(TaoVe(trangThai: trangThai), false, Now).lyDo);

    [Fact]
    public void VeHetHan_KhongDuocHuy() =>
        Assert.Equal("Vé đã hết hạn sử dụng.", VeService.tinhDieuKienHuy(TaoVe(hetHanSauGio: -1), false, Now).lyDo);

    [Theory]
    [InlineData(0, 0)]
    [InlineData(50, 9000)]
    [InlineData(100, 18000)]
    public void PhanTramHoanTuyBien(int phanTram, int tienHoan) =>
        Assert.Equal((decimal)tienHoan, VeService.tinhDieuKienHuy(TaoVe(phanTram: phanTram), false, Now).soTienHoan);

    [Fact]
    public void TienHoanKhongVuotSoTienThucTraKhiLamTron() =>
        Assert.Equal(999m, VeService.tinhDieuKienHuy(TaoVe(donGia: 999.5m, phanTram: 100), false, Now).soTienHoan);
}

// Unit test thuan cho ham che so CCCD/SĐT khi tra cuu khan cap.
public class CheSoUnitTests
{
    [Theory]
    [InlineData("079203001234", 3, 4, "079*****1234")] // CCCD
    [InlineData("0901234567", 3, 2, "090*****67")]     // SĐT
    [InlineData("  0901234567  ", 3, 2, "090*****67")]
    [InlineData("12345", 3, 4, "12345")]               // qua ngan, giu nguyen
    [InlineData("", 3, 4, "")]
    [InlineData(null, 3, 4, "")]
    public void CheSo_GiuDauCuoiCheGiua(string? goc, int dau, int cuoi, string mongDoi) =>
        Assert.Equal(mongDoi, SoatVeService.CheSo(goc, dau, cuoi));
}
