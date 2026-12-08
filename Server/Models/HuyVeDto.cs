namespace Server.Models;

public record HuyVeDto(Guid maVe, string? nganHang, string? soTaiKhoan, string? tenChuTaiKhoan,
    string? sdtLienHe, string? lyDo);

public record DieuKienHuyVeDto(bool coTheHuy, string? lyDo, decimal soTienVe, decimal? phanTramHoan,
    decimal? soTienHoan, DateTime hanHuyLuc);

public record XuLyHoanTienDto(string? maGiaoDichHoan, string? ghiChu);
