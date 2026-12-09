-- 12_ma_hoa_cccd.sql
-- Bo sung cot ma hoa CCCD (AES-256-GCM) va cot bam tra cuu (HMAC-SHA256) cho bang NguoiDung
-- An toan chay lai nhieu lan (idempotent).

SET QUOTED_IDENTIFIER ON;
GO

IF COL_LENGTH('dbo.NguoiDung', 'cccdMaHoa') IS NULL
BEGIN
    ALTER TABLE dbo.NguoiDung ADD cccdMaHoa VARBINARY(256) NULL;
END
GO

IF COL_LENGTH('dbo.NguoiDung', 'cccdBam') IS NULL
BEGIN
    ALTER TABLE dbo.NguoiDung ADD cccdBam BINARY(32) NULL;
END
GO

IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE name = 'UX_NguoiDung_cccdBam'
      AND object_id = OBJECT_ID('dbo.NguoiDung')
)
BEGIN
    CREATE UNIQUE INDEX UX_NguoiDung_cccdBam
        ON dbo.NguoiDung (cccdBam)
        WHERE cccdBam IS NOT NULL;
END
GO
