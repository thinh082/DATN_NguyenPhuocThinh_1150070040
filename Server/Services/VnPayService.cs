using System.Data;
using System.Globalization;
using System.Net;
using System.Security.Cryptography;
using System.Text;
using Microsoft.EntityFrameworkCore;
using Server.Data;
using Server.Entities;

namespace Server.Services;

public record ThongTinVnPay(string maWebsite, string biMat, string urlThanhToan, string urlTraVe, string phienBan);

public interface ICauHinhVnPay
{
    Task<ThongTinVnPay> LayAsync();
}

// Doc cau hinh VNPAY tu bang CauHinhCongThanhToan; chuoi bi mat duoc giai ma AES-256-GCM khi can dung.
public sealed class CauHinhVnPayTuCsdl(SmartBusDbContext db, IMatMaService matMa) : ICauHinhVnPay
{
    public async Task<ThongTinVnPay> LayAsync()
    {
        var c = await db.CauHinhCongThanhToans.AsNoTracking().FirstOrDefaultAsync(x => x.maCong == "VNPAY" && x.trangThai)
            ?? throw new InvalidOperationException("Chưa cấu hình cổng thanh toán VNPAY.");
        return new ThongTinVnPay(c.maWebsite, matMa.GiaiMaChuoiAes(c.biMatMaHoa)!, c.urlThanhToan, c.urlTraVe, c.phienBanApi);
    }
}

// Ky va kiem tra checksum VNPAY 2.1.0: sap xep tham so theo ten, URL-encode, HMAC-SHA512 bang vnp_HashSecret.
public static class VnPayChuKy
{
    public static string TaoChuoiKy(IEnumerable<KeyValuePair<string, string>> thamSo) =>
        string.Join("&", thamSo
            .Where(kv => kv.Key.StartsWith("vnp_", StringComparison.Ordinal) && kv.Key != "vnp_SecureHash" && kv.Key != "vnp_SecureHashType" && !string.IsNullOrEmpty(kv.Value))
            .OrderBy(kv => kv.Key, StringComparer.Ordinal)
            .Select(kv => WebUtility.UrlEncode(kv.Key) + "=" + WebUtility.UrlEncode(kv.Value)));

    public static string Ky(string duLieu, string biMat) =>
        Convert.ToHexString(HMACSHA512.HashData(Encoding.UTF8.GetBytes(biMat), Encoding.UTF8.GetBytes(duLieu))).ToLowerInvariant();

    public static bool KiemTra(IReadOnlyDictionary<string, string> thamSo, string biMat)
    {
        if (!thamSo.TryGetValue("vnp_SecureHash", out var nhan) || string.IsNullOrEmpty(nhan)) return false;
        var tinh = Ky(TaoChuoiKy(thamSo), biMat);
        return CryptographicOperations.FixedTimeEquals(Encoding.ASCII.GetBytes(tinh), Encoding.ASCII.GetBytes(nhan.ToLowerInvariant()));
    }
}

public record KetQuaIpn(string RspCode, string Message);

public sealed class VnPayService(SmartBusDbContext db, IVeService veService, ICauHinhVnPay cauHinh)
{
    public const string MaCong = "VNPAY";
    private static readonly TimeSpan HanThanhToan = TimeSpan.FromMinutes(15);

    private static string GioVietNam(DateTime utc) => utc.AddHours(7).ToString("yyyyMMddHHmmss", CultureInfo.InvariantCulture);

    // T4.09 [Service] Ký link bằng HMAC-SHA512
    public async Task<(string url, Guid maYeuCau, DateTime hetHanLuc)> TaoUrlThanhToanAsync(int nguoiDungId, long donHangId, string ip, DateTime nowUtc)
    {
        var cfg = await cauHinh.LayAsync();
        var donHang = await db.DonHangs.FirstOrDefaultAsync(x => x.id == donHangId)
            ?? throw new KeyNotFoundException("Không tìm thấy đơn hàng.");
        if (donHang.nguoiDungId != nguoiDungId) throw new UnauthorizedAccessException("Đơn hàng không thuộc về người dùng hiện tại.");
        if (donHang.trangThai != "ChoThanhToan") throw new InvalidOperationException($"Đơn hàng ở trạng thái {donHang.trangThai}, không thể thanh toán.");
        if (donHang.hetHanLuc <= nowUtc) throw new InvalidOperationException("Đơn hàng đã hết hạn thanh toán.");
        var soTien = donHang.tongGiaGoc - donHang.tongMienGiam;
        if (soTien <= 0) throw new InvalidOperationException("Đơn hàng không có số tiền cần thanh toán.");

        var thanhToan = new ThanhToan
        {
            donHangId = donHang.id,
            maYeuCau = Guid.NewGuid(),
            congThanhToan = MaCong,
            soTien = soTien,
            donViTien = "VND",
            trangThai = "KhoiTao",
            ngayTao = nowUtc
        };
        db.ThanhToans.Add(thanhToan);
        await db.SaveChangesAsync();

        var hetHan = donHang.hetHanLuc < nowUtc + HanThanhToan ? donHang.hetHanLuc : nowUtc + HanThanhToan;
        var thamSo = new Dictionary<string, string>
        {
            ["vnp_Version"] = cfg.phienBan,
            ["vnp_Command"] = "pay",
            ["vnp_TmnCode"] = cfg.maWebsite,
            ["vnp_Amount"] = ((long)decimal.Round(soTien * 100, 0)).ToString(CultureInfo.InvariantCulture),
            ["vnp_CurrCode"] = "VND",
            ["vnp_TxnRef"] = thanhToan.maYeuCau.ToString("N"),
            ["vnp_OrderInfo"] = $"Thanh toan don hang SmartBus {donHang.maDonHang:N}",
            ["vnp_OrderType"] = "other",
            ["vnp_Locale"] = "vn",
            ["vnp_ReturnUrl"] = cfg.urlTraVe,
            ["vnp_IpAddr"] = string.IsNullOrWhiteSpace(ip) ? "127.0.0.1" : ip,
            ["vnp_CreateDate"] = GioVietNam(nowUtc),
            ["vnp_ExpireDate"] = GioVietNam(hetHan)
        };
        var chuoi = VnPayChuKy.TaoChuoiKy(thamSo);
        return ($"{cfg.urlThanhToan}?{chuoi}&vnp_SecureHash={VnPayChuKy.Ky(chuoi, cfg.biMat)}", thanhToan.maYeuCau, hetHan);
    }

    // IPN: may chu VNPAY goi sang. Day la nguon su that duy nhat de ghi nhan ket qua va phat hanh ve.
    // Xử lý Thanh toán VNPAY
    // T4.11 [Service] Kiểm chữ ký, số tiền rồi phát hành vé (HT.01)
    public async Task<KetQuaIpn> XuLyIpnAsync(IReadOnlyDictionary<string, string> thamSo, DateTime nowUtc)
    {
        var cfg = await cauHinh.LayAsync();
        var noiDung = string.Join("&", thamSo.Select(kv => kv.Key + "=" + kv.Value));
        if (!VnPayChuKy.KiemTra(thamSo, cfg.biMat))
        {
            db.SuKienThanhToans.Add(new SuKienThanhToan
            {
                congThanhToan = MaCong, maSuKienCong = "SAI_CHU_KY:" + Guid.NewGuid().ToString("N"), noiDung = noiDung,
                chuKyHopLe = false, trangThaiXuLy = "BoQua", nhanLuc = nowUtc, xuLyLuc = nowUtc, loiXuLy = "Chữ ký không hợp lệ"
            });
            await db.SaveChangesAsync();
            return new("97", "Invalid signature");
        }

        string Lay(string k) => thamSo.TryGetValue(k, out var v) ? v : string.Empty;
        if (!Guid.TryParseExact(Lay("vnp_TxnRef"), "N", out var maYeuCau)) return new("01", "Order not found");

        await using var tx = await db.Database.BeginTransactionAsync(IsolationLevel.Serializable);
        var thanhToan = await db.ThanhToans.Include(x => x.donHang)
            .FirstOrDefaultAsync(x => x.maYeuCau == maYeuCau && x.congThanhToan == MaCong);
        if (thanhToan == null) return new("01", "Order not found");
        if (!long.TryParse(Lay("vnp_Amount"), NumberStyles.None, CultureInfo.InvariantCulture, out var soTienX100) || soTienX100 != (long)decimal.Round(thanhToan.soTien * 100, 0))
            return new("04", "Invalid amount");

        var maSuKien = $"{Lay("vnp_TxnRef")}:{Lay("vnp_TransactionNo")}:{Lay("vnp_ResponseCode")}";
        if (thanhToan.trangThai is not ("KhoiTao" or "DangXuLy") || await db.SuKienThanhToans.AnyAsync(x => x.congThanhToan == MaCong && x.maSuKienCong == maSuKien))
            return new("02", "Order already confirmed");

        var suKien = new SuKienThanhToan
        {
            congThanhToan = MaCong, maSuKienCong = maSuKien, thanhToanId = thanhToan.id, noiDung = noiDung,
            chuKyHopLe = true, trangThaiXuLy = "DaXuLy", nhanLuc = nowUtc, xuLyLuc = nowUtc
        };
        db.SuKienThanhToans.Add(suKien);

        var thanhCong = Lay("vnp_ResponseCode") == "00" && Lay("vnp_TransactionStatus") == "00";
        if (!thanhCong)
        {
            thanhToan.trangThai = "ThatBai";
            suKien.loiXuLy = $"VNPAY trả mã {Lay("vnp_ResponseCode")}";
            await db.SaveChangesAsync();
            await tx.CommitAsync();
            return new("00", "Confirm Success");
        }

        if (thanhToan.donHang.trangThai != "ChoThanhToan")
        {
            suKien.trangThaiXuLy = "BoQua";
            suKien.loiXuLy = $"Đơn hàng đang ở trạng thái {thanhToan.donHang.trangThai}";
            await db.SaveChangesAsync();
            await tx.CommitAsync();
            return new("02", "Order already confirmed");
        }

        thanhToan.trangThai = "ThanhCong";
        thanhToan.maGiaoDichCong = string.IsNullOrEmpty(Lay("vnp_TransactionNo")) ? maSuKien : Lay("vnp_TransactionNo");
        thanhToan.thanhCongLuc = nowUtc;
        thanhToan.donHang.trangThai = "DaThanhToan";
        await db.SaveChangesAsync();
        await veService.phatHanhVe(thanhToan.donHangId);
        await tx.CommitAsync();
        return new("00", "Confirm Success");
    }

    // Return URL: chi hien thi ket qua cho hanh khach, khong cap nhat CSDL.
    public async Task<(bool chuKyHopLe, bool thanhCong, string maGiaoDich)> KiemTraTraVeAsync(IReadOnlyDictionary<string, string> thamSo)
    {
        var cfg = await cauHinh.LayAsync();
        var hopLe = VnPayChuKy.KiemTra(thamSo, cfg.biMat);
        thamSo.TryGetValue("vnp_ResponseCode", out var ma);
        thamSo.TryGetValue("vnp_TransactionNo", out var gd);
        return (hopLe, hopLe && ma == "00", gd ?? string.Empty);
    }

    public async Task<object> LayTrangThaiAsync(int nguoiDungId, long donHangId)
    {
        var don = await db.DonHangs.AsNoTracking().Where(x => x.id == donHangId && x.nguoiDungId == nguoiDungId)
            .Select(x => new { x.id, x.trangThai }).FirstOrDefaultAsync()
            ?? throw new KeyNotFoundException("Không tìm thấy đơn hàng.");
        var tt = await db.ThanhToans.AsNoTracking().Where(x => x.donHangId == donHangId && x.congThanhToan == MaCong)
            .OrderByDescending(x => x.id).Select(x => x.trangThai).FirstOrDefaultAsync();
        return new { donHangId = don.id, trangThaiDonHang = don.trangThai, trangThaiThanhToan = tt };
    }
}
