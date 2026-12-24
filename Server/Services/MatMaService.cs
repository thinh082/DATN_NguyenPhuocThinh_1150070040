using System.Security.Cryptography;
using System.Text;

namespace Server.Services;

public interface IMatMaService
{
    (byte[] duLieuDaKy, byte[] chuKy) KySoDuLieu(string thongTinVe, ECDsa ecdsaPrivate);
    bool XacThucChuKy(byte[] duLieu, byte[] chuKy, string publicKeyPem);
    byte[] SinhBiMatTotp();
    byte[] PhaiSinhBiMatTotp(Guid maVe, byte[]? salt = null, byte[]? khoaGoc = null);
    string TinhMaTotp(byte[] biMat, DateTime thoiDiem, int chuKyGiay = 30, int soChuSo = 8);
    bool XacThucMaTotp(byte[] biMat, string maTotp, DateTime thoiDiem, int chuKyGiay = 30, int soChuSo = 8, int dungSai = 1);
    byte[] MaHoaAes(byte[] duLieuGoc, byte[]? khoa = null);
    byte[] GiaiMaAes(byte[] duLieuMaHoa, byte[]? khoa = null);
    byte[]? MaHoaChuoiAes(string? chuoi, byte[]? khoa = null);
    string? GiaiMaChuoiAes(byte[]? duLieuMaHoa, byte[]? khoa = null);
    byte[] BamTraCuu(string giaTri, string nguCanh = "smartbus:lookup:cccd:v1", byte[]? khoa = null);
    long TinhBuocThoiGian(DateTime thoiDiem, int chuKyGiay = 30);
    int TinhSoGiayConLai(DateTime thoiDiem, int chuKyGiay = 30);
}

public class MatMaService : IMatMaService
{
    private readonly IConfiguration? _configuration;

    public MatMaService(IConfiguration? configuration = null) => _configuration = configuration;

    private byte[] LayKhoa(byte[]? khoa)
    {
        var key = khoa ?? Convert.FromBase64String(_configuration?["Security:TotpEncryptionKey"]
            ?? throw new InvalidOperationException("Chua cau hinh Security:TotpEncryptionKey (Base64, 32 byte)."));
        if (key.Length != 32) throw new CryptographicException("Khoa AES-GCM phai co 32 byte.");
        return key;
    }

    // HT.02 Ký ECDSA | dùng cho 3, 4
    public (byte[] duLieuDaKy, byte[] chuKy) KySoDuLieu(string thongTinVe, ECDsa ecdsaPrivate) // ECDSA Ký vé
    {
        var duLieuBytes = Encoding.UTF8.GetBytes(thongTinVe);
        var chuKyBytes = ecdsaPrivate.SignData(duLieuBytes, HashAlgorithmName.SHA256);
        return (duLieuBytes, chuKyBytes);
    }

    // HT.11 Máy chủ kiểm chữ ký | dùng cho 7
    public bool XacThucChuKy(byte[] duLieu, byte[] chuKy, string publicKeyPem) // kiểm tra chữ ký ECDSA
    {
        try
        {
            using var ecdsa = ECDsa.Create();
            ecdsa.ImportFromPem(publicKeyPem);
            return ecdsa.VerifyData(duLieu, chuKy, HashAlgorithmName.SHA256);
        }
        catch
        {
            return false;
        }
    }

    public byte[] SinhBiMatTotp()
    {
        var biMat = new byte[32];
        RandomNumberGenerator.Fill(biMat);
        return biMat;
    }

    // Xử lý Sinh bí mật TOTP
    // HT.03 Sinh bí mật TOTP (HKDF) | dùng cho 3, 4
    public byte[] PhaiSinhBiMatTotp(Guid maVe, byte[]? salt = null, byte[]? khoaGoc = null) // bí mật TOTP riêng cho từng vé nè
    {
        var ikm = khoaGoc;
        if (ikm is null)
        {
            var configuredKey = _configuration?["Security:TotpMasterKey"];
            if (string.IsNullOrWhiteSpace(configuredKey))
                configuredKey = _configuration?["Security:TotpEncryptionKey"];
            if (string.IsNullOrWhiteSpace(configuredKey))
                throw new InvalidOperationException("Chua cau hinh Security:TotpMasterKey hoac Security:TotpEncryptionKey (Base64, 32 byte).");
            ikm = Convert.FromBase64String(configuredKey);
        }
        if (ikm.Length != 32)
            throw new CryptographicException("Khoa goc phai sinh bi mat TOTP phai co 32 byte.");

        var saltBytes = salt ?? RandomNumberGenerator.GetBytes(16);
        var info = Encoding.UTF8.GetBytes($"smartbus:totp:v1:{maVe:D}");
        return HKDF.DeriveKey(HashAlgorithmName.SHA256, ikm, 32, saltBytes, info);
    }

    public long TinhBuocThoiGian(DateTime thoiDiem, int chuKyGiay = 30) // tính số bước 30 giây
    {
        var unixTimestamp = new DateTimeOffset(thoiDiem.ToUniversalTime()).ToUnixTimeSeconds();
        return unixTimestamp / chuKyGiay;
    }

    public int TinhSoGiayConLai(DateTime thoiDiem, int chuKyGiay = 30)
    {
        var unixTimestamp = new DateTimeOffset(thoiDiem.ToUniversalTime()).ToUnixTimeSeconds();
        return (int)(chuKyGiay - (unixTimestamp % chuKyGiay));
    }

    // HT.08 Tính mã TOTP ở máy chủ | dùng cho 3, 4, 7
    public string TinhMaTotp(byte[] biMat, DateTime thoiDiem, int chuKyGiay = 30, int soChuSo = 8) // sinh 8 số
    {
        var buoc = TinhBuocThoiGian(thoiDiem, chuKyGiay);
        var buocBytes = BitConverter.GetBytes(buoc);
        if (BitConverter.IsLittleEndian)
        {
            Array.Reverse(buocBytes);
        }

        using var hmac = new HMACSHA256(biMat);
        var hash = hmac.ComputeHash(buocBytes);

        int offset = hash[^1] & 0x0F;
        int binaryCode = ((hash[offset] & 0x7F) << 24)
                       | ((hash[offset + 1] & 0xFF) << 16)
                       | ((hash[offset + 2] & 0xFF) << 8)
                       | (hash[offset + 3] & 0xFF);

        int modulo = (int)Math.Pow(10, soChuSo);
        int otp = binaryCode % modulo;
        return otp.ToString().PadLeft(soChuSo, '0');
    }

    public bool XacThucMaTotp(byte[] biMat, string maTotp, DateTime thoiDiem, int chuKyGiay = 30, int soChuSo = 8, int dungSai = 1) // kiểm tra khoảng trước và sau 30s
    {
        var buocGoc = TinhBuocThoiGian(thoiDiem, chuKyGiay);

        for (int i = -dungSai; i <= dungSai; i++)
        {
            var buocThu = buocGoc + i;
            var buocBytes = BitConverter.GetBytes(buocThu);
            if (BitConverter.IsLittleEndian)
            {
                Array.Reverse(buocBytes);
            }

            using var hmac = new HMACSHA256(biMat);
            var hash = hmac.ComputeHash(buocBytes);

            int offset = hash[^1] & 0x0F;
            int binaryCode = ((hash[offset] & 0x7F) << 24)
                           | ((hash[offset + 1] & 0xFF) << 16)
                           | ((hash[offset + 2] & 0xFF) << 8)
                           | (hash[offset + 3] & 0xFF);

            int modulo = (int)Math.Pow(10, soChuSo);
            string otp = (binaryCode % modulo).ToString().PadLeft(soChuSo, '0');

            if (otp == maTotp)
            {
                return true;
            }
        }

        return false;
    }

    // HT.04 Mã hóa AES-GCM | dùng cho 1, 3, 4, 5
    public byte[] MaHoaAes(byte[] duLieuGoc, byte[]? khoa = null) // mã hóa bằng thuật toán AES-256-GCM
    {
        var nonce = RandomNumberGenerator.GetBytes(12);
        var ciphertext = new byte[duLieuGoc.Length];
        var tag = new byte[16];
        using var aes = new AesGcm(LayKhoa(khoa), 16);
        aes.Encrypt(nonce, duLieuGoc, ciphertext, tag);
        return nonce.Concat(tag).Concat(ciphertext).ToArray();
    }

    // HT.05 Giải mã AES-GCM | dùng cho 1, 3, 4, 5, 6, 7
    public byte[] GiaiMaAes(byte[] duLieuMaHoa, byte[]? khoa = null)
    {
        if (duLieuMaHoa.Length < 28) throw new CryptographicException("Du lieu AES-GCM khong hop le.");
        var plaintext = new byte[duLieuMaHoa.Length - 28];
        using var aes = new AesGcm(LayKhoa(khoa), 16);
        aes.Decrypt(duLieuMaHoa.AsSpan(0, 12), duLieuMaHoa.AsSpan(28), duLieuMaHoa.AsSpan(12, 16), plaintext);
        return plaintext;
    }

    public byte[]? MaHoaChuoiAes(string? chuoi, byte[]? khoa = null)
    {
        if (string.IsNullOrWhiteSpace(chuoi)) return null;
        return MaHoaAes(Encoding.UTF8.GetBytes(chuoi.Trim()), khoa);
    }

    public string? GiaiMaChuoiAes(byte[]? duLieuMaHoa, byte[]? khoa = null)
    {
        if (duLieuMaHoa == null || duLieuMaHoa.Length == 0) return null;
        return Encoding.UTF8.GetString(GiaiMaAes(duLieuMaHoa, khoa));
    }

    // HT.10 Băm HMAC để tra cứu | dùng cho 1, 6
    public byte[] BamTraCuu(string giaTri, string nguCanh = "smartbus:lookup:cccd:v1", byte[]? khoa = null)
    {
        var chuanHoa = giaTri.Trim();
        using var hmac = new HMACSHA256(LayKhoa(khoa));
        return hmac.ComputeHash(Encoding.UTF8.GetBytes($"{nguCanh}:{chuanHoa}"));
    }
}
