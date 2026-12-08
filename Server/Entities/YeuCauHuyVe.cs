namespace Server.Entities;

public class YeuCauHuyVe
{
    public long id { get; set; }
    public long veId { get; set; }
    public int nguoiDungId { get; set; }
    public long donHangId { get; set; }
    public string? lyDo { get; set; }
    public decimal soTienVe { get; set; }
    public decimal phanTramHoan { get; set; }
    public decimal soTienHoan { get; set; }
    public string nganHang { get; set; } = null!;
    public string tenChuTaiKhoan { get; set; } = null!;
    public string sdtLienHe { get; set; } = null!;
    public byte[] soTaiKhoanMaHoa { get; set; } = null!;
    public string soTaiKhoanCuoi { get; set; } = null!;
    public string trangThai { get; set; } = ChoHoanTien;
    public DateTime taoLuc { get; set; }
    public DateTime? xuLyLuc { get; set; }
    public int? nguoiXuLyId { get; set; }
    public string? maGiaoDichHoan { get; set; }
    public string? ghiChuXuLy { get; set; }

    public Ve ve { get; set; } = null!;
    public DonHang donHang { get; set; } = null!;
    public NguoiDung nguoiDung { get; set; } = null!;
    public NguoiDung? nguoiXuLy { get; set; }

    public const string ChoHoanTien = "ChoHoanTien";
    public const string DaHoanTien = "DaHoanTien";
    public const string TuChoi = "TuChoi";
}
