namespace Server.Entities;

public class MocLoTrinh
{
    public int id { get; set; }
    public int loTrinhId { get; set; }
    public short thuTu { get; set; }
    public string tenDiem { get; set; } = null!;
    public byte vung { get; set; }

    public LoTrinh loTrinh { get; set; } = null!;
}
