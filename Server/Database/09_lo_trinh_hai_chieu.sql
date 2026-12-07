/*
  SmartBus - Bo sung lo trinh 2 chieu (Di/Ve) cho tat ca tuyen va chuyen xe chieu Ve dang chay.
  - Chuan hoa ten lo trinh theo ten tuyen: "A → B" (Di) va "B → A" (Ve).
  - Tao LoTrinh chieu Ve cho tuyen chua co; sao chep tram dung theo thu tu dao nguoc (neu chieu Di co tram).
  - Tao 1 XeBuyt rieng (bien so 51C-xxx.xx) va 1 ChuyenXe DangChay chieu Ve cho moi tuyen chua co chuyen Ve dang chay.
  - Dong bo tuyen 01 (Ga Ba Son - Ben xe buyt Cho Lon) va tuyen 150 (Cho Lon - Ben xe Mien Dong moi) voi ten tuyen.
  - Tach xe dung chung giua 2 tuyen (do trung bien so trong seed 05) sang xe 51D-xxx.xx.
  Script idempotent, chay lai nhieu lan an toan. Yeu cau SQL Server 2016+ (OPENJSON).
*/
SET NOCOUNT ON;
SET QUOTED_IDENTIFIER ON;
SET XACT_ABORT ON;

BEGIN TRANSACTION;

-- 1. Tram Ga Ba Son cho tuyen 01, doi ten tram cuoi tuyen 150 theo ten tuyen
IF NOT EXISTS (SELECT 1 FROM dbo.TramDung WHERE maTram = 'GBS01')
    INSERT INTO dbo.TramDung (maTram, tenTram, diaChi, viDo, kinhDo, trangThai)
    VALUES ('GBS01', N'Ga metro Ba Son', N'Tôn Đức Thắng, Phường Sài Gòn, TP.HCM', 10.781590, 106.706850, 1);

UPDATE dbo.TramDung
SET tenTram = N'Bến xe Miền Đông mới', diaChi = N'501 Hoàng Hữu Nam, Phường Tăng Nhơn Phú, TP.HCM', viDo = 10.878400, kinhDo = 106.815600
WHERE maTram = 'TV01';

DECLARE @tramGBS int = (SELECT id FROM dbo.TramDung WHERE maTram = 'GBS01');
DECLARE @tuyen01 int = (SELECT id FROM dbo.TuyenXe WHERE maTuyen = '01');
DECLARE @lt01Di int = (SELECT TOP 1 id FROM dbo.LoTrinh WHERE tuyenXeId = @tuyen01 AND chieu = 'Di' ORDER BY phienBan DESC);
DECLARE @lt01Ve int = (SELECT TOP 1 id FROM dbo.LoTrinh WHERE tuyenXeId = @tuyen01 AND chieu = 'Ve' ORDER BY phienBan DESC);

-- Tuyen 01 chieu Di: Ga Ba Son la tram dau
IF @lt01Di IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.LoTrinhTramDung WHERE loTrinhId = @lt01Di AND tramDungId = @tramGBS)
BEGIN
    UPDATE dbo.LoTrinhTramDung
    SET thuTu = thuTu + 1,
        khoangCachTuDauKm = ISNULL(khoangCachTuDauKm, 0) + 1.5,
        phutTuDau = ISNULL(phutTuDau, 0) + 5
    WHERE loTrinhId = @lt01Di;
    INSERT INTO dbo.LoTrinhTramDung (loTrinhId, tramDungId, thuTu, khoangCachTuDauKm, phutTuDau)
    VALUES (@lt01Di, @tramGBS, 1, 0, 0);
END

-- Tuyen 01 chieu Ve: Ga Ba Son la tram cuoi
IF @lt01Ve IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.LoTrinhTramDung WHERE loTrinhId = @lt01Ve AND tramDungId = @tramGBS)
    INSERT INTO dbo.LoTrinhTramDung (loTrinhId, tramDungId, thuTu, khoangCachTuDauKm, phutTuDau)
    SELECT @lt01Ve, @tramGBS, MAX(thuTu) + 1, MAX(ISNULL(khoangCachTuDauKm, 0)) + 1.5, MAX(ISNULL(phutTuDau, 0)) + 5
    FROM dbo.LoTrinhTramDung WHERE loTrinhId = @lt01Ve;

-- 2. Ten chieu Ve = cac doan cua ten tuyen dao nguoc
DECLARE @TenLoTrinh TABLE (tuyenXeId int PRIMARY KEY, tenDi nvarchar(200) NOT NULL, tenVe nvarchar(200) NOT NULL);

INSERT INTO @TenLoTrinh (tuyenXeId, tenDi, tenVe)
SELECT
    t.id,
    LEFT(REPLACE(t.tenTuyen, N' - ', N' → '), 200),
    LEFT(ISNULL(STUFF((
        SELECT N' → ' + LTRIM(RTRIM(j.[value]))
        FROM OPENJSON(N'["' + REPLACE(STRING_ESCAPE(t.tenTuyen, 'json'), N' - ', N'","') + N'"]') j
        ORDER BY CAST(j.[key] AS int) DESC
        FOR XML PATH(''), TYPE).value('.', 'nvarchar(max)'), 1, 3, N''), t.tenTuyen), 200)
FROM dbo.TuyenXe t;

UPDATE lt
SET tenLoTrinh = CASE lt.chieu WHEN 'Di' THEN n.tenDi ELSE n.tenVe END
FROM dbo.LoTrinh lt
INNER JOIN @TenLoTrinh n ON n.tuyenXeId = lt.tuyenXeId;

-- 3. Tao LoTrinh chieu Ve cho tuyen chua co
INSERT INTO dbo.LoTrinh (tuyenXeId, chieu, phienBan, tenLoTrinh, hieuLucTu, hieuLucDen)
SELECT t.id, 'Ve', 1, n.tenVe, '2026-07-01T00:00:00', NULL
FROM dbo.TuyenXe t
INNER JOIN @TenLoTrinh n ON n.tuyenXeId = t.id
WHERE t.trangThai = 1
  AND EXISTS (SELECT 1 FROM dbo.LoTrinh d WHERE d.tuyenXeId = t.id AND d.chieu = 'Di')
  AND NOT EXISTS (SELECT 1 FROM dbo.LoTrinh v WHERE v.tuyenXeId = t.id AND v.chieu = 'Ve');

-- Sao chep tram chieu Di theo thu tu nguoc cho lo trinh Ve chua co tram
;WITH Di AS (
    SELECT lt.tuyenXeId, lt.id AS loTrinhId
    FROM dbo.LoTrinh lt
    WHERE lt.chieu = 'Di'
      AND lt.phienBan = (SELECT MAX(x.phienBan) FROM dbo.LoTrinh x WHERE x.tuyenXeId = lt.tuyenXeId AND x.chieu = 'Di')
), Ve AS (
    SELECT lt.tuyenXeId, lt.id AS loTrinhId
    FROM dbo.LoTrinh lt
    WHERE lt.chieu = 'Ve'
      AND lt.phienBan = (SELECT MAX(x.phienBan) FROM dbo.LoTrinh x WHERE x.tuyenXeId = lt.tuyenXeId AND x.chieu = 'Ve')
      AND NOT EXISTS (SELECT 1 FROM dbo.LoTrinhTramDung s WHERE s.loTrinhId = lt.id)
), TongDi AS (
    SELECT loTrinhId, MAX(thuTu) AS maxThuTu, MAX(khoangCachTuDauKm) AS maxKm, MAX(phutTuDau) AS maxPhut
    FROM dbo.LoTrinhTramDung GROUP BY loTrinhId
)
INSERT INTO dbo.LoTrinhTramDung (loTrinhId, tramDungId, thuTu, khoangCachTuDauKm, phutTuDau)
SELECT ve.loTrinhId, s.tramDungId, td.maxThuTu - s.thuTu + 1, td.maxKm - s.khoangCachTuDauKm, td.maxPhut - s.phutTuDau
FROM Ve ve
INNER JOIN Di di ON di.tuyenXeId = ve.tuyenXeId
INNER JOIN dbo.LoTrinhTramDung s ON s.loTrinhId = di.loTrinhId
INNER JOIN TongDi td ON td.loTrinhId = di.loTrinhId;

-- 4. Xe va chuyen chieu Ve dang chay cho moi tuyen chua co
DECLARE @VeCanTao TABLE (tuyenXeId int PRIMARY KEY, loTrinhId int NOT NULL, bienSo varchar(20) NOT NULL);

INSERT INTO @VeCanTao (tuyenXeId, loTrinhId, bienSo)
SELECT
    t.id,
    (SELECT TOP 1 lt.id FROM dbo.LoTrinh lt WHERE lt.tuyenXeId = t.id AND lt.chieu = 'Ve' ORDER BY lt.phienBan DESC, lt.id),
    '51C-' + LEFT(RIGHT('00000' + CAST(t.id AS varchar(10)), 5), 3) + '.' + RIGHT('00000' + CAST(t.id AS varchar(10)), 2)
FROM dbo.TuyenXe t
WHERE t.trangThai = 1
  AND EXISTS (SELECT 1 FROM dbo.LoTrinh lt WHERE lt.tuyenXeId = t.id AND lt.chieu = 'Ve')
  AND NOT EXISTS (
      SELECT 1 FROM dbo.ChuyenXe cx
      INNER JOIN dbo.LoTrinh lt ON lt.id = cx.loTrinhId
      WHERE lt.tuyenXeId = t.id AND lt.chieu = 'Ve' AND cx.trangThai = 'DangChay'
  );

INSERT INTO dbo.XeBuyt (bienSo, maQrTinh, sucChua, trangThai)
SELECT c.bienSo, NEWID(), 45, 1
FROM @VeCanTao c
WHERE NOT EXISTS (SELECT 1 FROM dbo.XeBuyt x WHERE x.bienSo = c.bienSo);

DECLARE @now datetime2(3) = SYSUTCDATETIME();

INSERT INTO dbo.ChuyenXe (loTrinhId, xeBuytId, gioKhoiHanhDuKien, gioKetThucDuKien, gioKhoiHanhThucTe, gioKetThucThucTe, trangThai)
SELECT c.loTrinhId, x.id, @now, DATEADD(HOUR, 12, @now), @now, NULL, 'DangChay'
FROM @VeCanTao c
INNER JOIN dbo.XeBuyt x ON x.bienSo = c.bienSo
WHERE NOT EXISTS (SELECT 1 FROM dbo.ChuyenXe o WHERE o.xeBuytId = x.id AND o.trangThai = 'DangChay');

-- 5. Tach xe dung chung: seed 05 sinh trung bien so giua tuyen id N va N+1000 (vd 51B-202.33)
DECLARE @XeTrung TABLE (chuyenXeId bigint PRIMARY KEY, bienSoMoi varchar(20) NOT NULL);

INSERT INTO @XeTrung (chuyenXeId, bienSoMoi)
SELECT c.id,
    '51D-' + LEFT(RIGHT('00000' + CAST(lt.tuyenXeId AS varchar(10)), 5), 3) + '.' + RIGHT('00000' + CAST(lt.tuyenXeId AS varchar(10)), 2)
FROM dbo.ChuyenXe c
INNER JOIN dbo.LoTrinh lt ON lt.id = c.loTrinhId
WHERE c.trangThai = 'DangChay'
  AND EXISTS (
      SELECT 1 FROM dbo.ChuyenXe o
      INNER JOIN dbo.LoTrinh olt ON olt.id = o.loTrinhId
      WHERE o.trangThai = 'DangChay' AND o.xeBuytId = c.xeBuytId AND o.id <> c.id AND olt.tuyenXeId < lt.tuyenXeId
  );

INSERT INTO dbo.XeBuyt (bienSo, maQrTinh, sucChua, trangThai)
SELECT DISTINCT t.bienSoMoi, NEWID(), 45, 1
FROM @XeTrung t
WHERE NOT EXISTS (SELECT 1 FROM dbo.XeBuyt x WHERE x.bienSo = t.bienSoMoi);

UPDATE c
SET xeBuytId = x.id
FROM dbo.ChuyenXe c
INNER JOIN @XeTrung t ON t.chuyenXeId = c.id
INNER JOIN dbo.XeBuyt x ON x.bienSo = t.bienSoMoi;

COMMIT TRANSACTION;

SELECT lt.chieu, COUNT(*) AS soChuyenDangChay
FROM dbo.ChuyenXe cx
INNER JOIN dbo.LoTrinh lt ON lt.id = cx.loTrinhId
WHERE cx.trangThai = 'DangChay'
GROUP BY lt.chieu;
