using System.Net;
using System.Text.Json;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Server.Commons;
using Server.Services;

namespace Server.Controllers;

public record TaoUrlVnPayDto(long donHangId);

[ApiController]
[Route("api/[controller]")]
public class ThanhToanController(VnPayService vnPay) : ControllerBase
{
    private int UserId => int.Parse(User.FindFirst("id")!.Value);

    private IReadOnlyDictionary<string, string> ThamSo() =>
        Request.Query.ToDictionary(x => x.Key, x => x.Value.ToString());

    private string DiaChiIp()
    {
        var chuyenTiep = Request.Headers["X-Forwarded-For"].ToString().Split(',')[0].Trim();
        var ip = !string.IsNullOrEmpty(chuyenTiep) ? chuyenTiep : HttpContext.Connection.RemoteIpAddress?.MapToIPv4().ToString();
        return string.IsNullOrEmpty(ip) || ip == "0.0.0.1" ? "127.0.0.1" : ip;
    }

    // T4.08 [API] Tạo link VNPAY
    [HttpPost("vnpay/tao-url")]
    [Authorize(Roles = "HanhKhach")]
    public async Task<IActionResult> TaoUrl([FromBody] TaoUrlVnPayDto dto)
    {
        try
        {
            var (url, maYeuCau, hetHanLuc) = await vnPay.TaoUrlThanhToanAsync(UserId, dto.donHangId, DiaChiIp(), DateTime.UtcNow);
            return Ok(KetQuaPhanHoi.ThanhCong(new { url, maYeuCau, hetHanLuc }, "Tạo liên kết thanh toán VNPAY thành công"));
        }
        catch (KeyNotFoundException ex) { return NotFound(KetQuaPhanHoi.ThatBai(ex.Message, 404)); }
        catch (UnauthorizedAccessException ex) { return StatusCode(403, KetQuaPhanHoi.ThatBai(ex.Message, 403)); }
        catch (InvalidOperationException ex) { return Conflict(KetQuaPhanHoi.ThatBai(ex.Message, 409)); }
    }

    // VNPAY goi IPN (server -> server) va doc dung ten truong RspCode/Message.
    // T4.10 [API] VNPAY gọi về (IPN)
    [HttpGet("vnpay-ipn")]
    [AllowAnonymous]
    public async Task<IActionResult> Ipn()
    {
        KetQuaIpn kq;
        try { kq = await vnPay.XuLyIpnAsync(ThamSo(), DateTime.UtcNow); }
        catch { kq = new("99", "Unknown error"); }
        return Content(JsonSerializer.Serialize(kq), "application/json");
    }

    [HttpGet("vnpay-return")]
    [AllowAnonymous]
    public async Task<IActionResult> TraVe()
    {
        var (hopLe, thanhCong, maGiaoDich) = await vnPay.KiemTraTraVeAsync(ThamSo());
        var tieuDe = !hopLe ? "Dữ liệu trả về không hợp lệ" : thanhCong ? "Thanh toán thành công" : "Thanh toán không thành công";
        var moTa = !hopLe ? "Chữ ký không khớp, giao dịch không được ghi nhận."
            : thanhCong ? "Vé sẽ được phát hành vào ví sau khi hệ thống nhận xác nhận từ VNPAY."
            : "Giao dịch đã bị hủy hoặc thất bại. Bạn có thể thử thanh toán lại trong ứng dụng.";
        var html = $$"""
            <!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
            <title>SmartBus – {{WebUtility.HtmlEncode(tieuDe)}}</title>
            <style>body{font-family:system-ui,sans-serif;background:#F4F6F9;color:#0F172A;display:flex;min-height:100vh;align-items:center;justify-content:center;margin:0}
            .c{background:#fff;border:1px solid #E2E8F0;border-radius:16px;padding:24px;max-width:420px;text-align:center}
            h1{font-size:20px;color:{{(thanhCong ? "#166534" : "#991B1B")}}}p{color:#475569}</style></head>
            <body><div class="c"><h1>{{WebUtility.HtmlEncode(tieuDe)}}</h1><p>{{WebUtility.HtmlEncode(moTa)}}</p>
            {{(string.IsNullOrEmpty(maGiaoDich) ? "" : $"<p>Mã giao dịch VNPAY: <b>{WebUtility.HtmlEncode(maGiaoDich)}</b></p>")}}
            <p>Bạn có thể đóng trang này và quay lại ứng dụng SmartBus.</p></div></body></html>
            """;
        return Content(html, "text/html; charset=utf-8");
    }

    [HttpGet("trang-thai")]
    [Authorize(Roles = "HanhKhach")]
    public async Task<IActionResult> TrangThai([FromQuery] long donHangId)
    {
        try { return Ok(KetQuaPhanHoi.ThanhCong(await vnPay.LayTrangThaiAsync(UserId, donHangId))); }
        catch (KeyNotFoundException ex) { return NotFound(KetQuaPhanHoi.ThatBai(ex.Message, 404)); }
    }
}
