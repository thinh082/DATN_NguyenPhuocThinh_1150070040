namespace Server.Services;

public static class GiaVung
{
    // thuTu tinh tu 1; moc dau thuoc vung 1, moc cuoi thuoc vung soMuc (cung cong thuc voi tools/sinh_moc_gia_vung.py)
    // T8.07 [Service] Đổi thứ tự trạm ra vùng
    public static int TinhVung(int thuTu, int soMoc, int soMuc)
    {
        if (thuTu < 1 || thuTu > soMoc || soMuc < 1) throw new ArgumentOutOfRangeException(nameof(thuTu));
        var span = soMoc - 1;
        return span == 0 ? 1 : 1 + (2 * (thuTu - 1) * (soMuc - 1) + span) / (2 * span);
    }

    // T8.08 [Service] Tính bậc giá từ vùng lên, vùng xuống
    public static int TinhBac(int vungLen, int vungXuong) => vungXuong - vungLen + 1;

    // T8.09 [Service] Tính tiền miễn giảm của chặng
    public static decimal TinhMienGiam(decimal giaChang, decimal giaGocToanTuyen, decimal mienGiamToanTuyen) =>
        giaGocToanTuyen > 0 ? Math.Min(giaChang, Math.Round(giaChang * mienGiamToanTuyen / giaGocToanTuyen, 0)) : 0m;
}
