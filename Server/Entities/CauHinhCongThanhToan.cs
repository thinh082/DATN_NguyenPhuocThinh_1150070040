namespace Server.Entities;

public class CauHinhCongThanhToan
{
    public int id { get; set; }
    public string maCong { get; set; } = null!;
    public string maWebsite { get; set; } = null!;
    public string urlThanhToan { get; set; } = null!;
    public string urlTraVe { get; set; } = null!;
    public string? urlIpn { get; set; }
    public byte[] biMatMaHoa { get; set; } = null!;
    public string phienBanApi { get; set; } = "2.1.0";
    public string moiTruong { get; set; } = "Sandbox";
    public bool trangThai { get; set; } = true;
    public DateTime ngayCapNhat { get; set; }
}
