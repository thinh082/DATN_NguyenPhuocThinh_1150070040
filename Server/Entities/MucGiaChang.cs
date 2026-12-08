namespace Server.Entities;

public class MucGiaChang
{
    public int id { get; set; }
    public int tuyenXeId { get; set; }
    public byte bac { get; set; }
    public decimal giaGoc { get; set; }
    public string? canCuChinhSach { get; set; }

    public TuyenXe tuyenXe { get; set; } = null!;
}
