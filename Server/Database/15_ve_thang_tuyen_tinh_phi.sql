-- 15. Bieu gia ve thang (nhom Pho thong) cho cac tuyen tinh phi dang hoat dong.
-- Gia minh hoa = 20 x gia ve luot toan tuyen (Pho thong), quan tri vien sua duoc tren Web Admin > Bieu gia.
-- Chi them tuyen chua co ve thang, chay lai nhieu lan khong loi, khong xoa du lieu.
SET NOCOUNT ON;
SET XACT_ABORT ON;
GO

INSERT INTO dbo.GiaVe (maLoaiVe, nhomDoiTuongId, tuyenXeId, giaGoc, soTienMienGiam, hieuLucTu, hieuLucDen, canCuChinhSach, trangThai, phanTramHoan)
SELECT N'VeThang', l.nhomDoiTuongId, l.tuyenXeId, l.giaGoc * 20, 0, SYSUTCDATETIME(), NULL,
       N'Vé tháng 1 tuyến, giá minh họa bằng 20 lần giá vé lượt toàn tuyến', 1, 90
FROM dbo.GiaVe l
JOIN dbo.TuyenXe t ON t.id = l.tuyenXeId
WHERE l.maLoaiVe = N'VeLuot' AND l.nhomDoiTuongId = 1 AND l.trangThai = 1
  AND t.trangThai = 1 AND t.chinhSachMienPhiId IS NULL
  AND NOT EXISTS (SELECT 1 FROM dbo.GiaVe v WHERE v.maLoaiVe = N'VeThang' AND v.tuyenXeId = l.tuyenXeId AND v.nhomDoiTuongId = 1);
GO

SELECT COUNT(*) AS soVeThangTuyenTinhPhi
FROM dbo.GiaVe v JOIN dbo.TuyenXe t ON t.id = v.tuyenXeId
WHERE v.maLoaiVe = N'VeThang' AND v.trangThai = 1 AND t.chinhSachMienPhiId IS NULL;
GO
