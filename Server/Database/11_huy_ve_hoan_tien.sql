SET QUOTED_IDENTIFIER ON;
SET XACT_ABORT ON;
SET NOCOUNT ON;
BEGIN TRANSACTION;

IF COL_LENGTH(N'dbo.GiaVe', N'phanTramHoan') IS NULL
BEGIN
    ALTER TABLE dbo.GiaVe ADD phanTramHoan decimal(5,2) NULL
        CONSTRAINT CK_GiaVe_phanTramHoan CHECK (phanTramHoan BETWEEN 0 AND 100);
    EXEC(N'UPDATE dbo.GiaVe SET phanTramHoan = 90
           WHERE maLoaiVe IN (''VeLuot'', ''VeThang'') AND giaGoc > soTienMienGiam');
END;

IF OBJECT_ID(N'dbo.YeuCauHuyVe', N'U') IS NULL
    CREATE TABLE dbo.YeuCauHuyVe (
        id bigint IDENTITY PRIMARY KEY,
        veId bigint NOT NULL UNIQUE REFERENCES dbo.Ve(id),
        nguoiDungId int NOT NULL REFERENCES dbo.NguoiDung(id),
        donHangId bigint NOT NULL REFERENCES dbo.DonHang(id),
        lyDo nvarchar(500) NULL,
        soTienVe decimal(18,2) NOT NULL,
        phanTramHoan decimal(5,2) NOT NULL CHECK (phanTramHoan BETWEEN 0 AND 100),
        soTienHoan decimal(18,2) NOT NULL,
        nganHang nvarchar(100) NOT NULL,
        tenChuTaiKhoan nvarchar(150) NOT NULL,
        sdtLienHe varchar(15) NOT NULL,
        soTaiKhoanMaHoa varbinary(512) NOT NULL,
        soTaiKhoanCuoi char(4) NOT NULL,
        trangThai varchar(20) NOT NULL DEFAULT 'ChoHoanTien',
        taoLuc datetime2(3) NOT NULL DEFAULT SYSUTCDATETIME(),
        xuLyLuc datetime2(3) NULL,
        nguoiXuLyId int NULL REFERENCES dbo.NguoiDung(id),
        maGiaoDichHoan varchar(100) NULL,
        ghiChuXuLy nvarchar(500) NULL,
        CONSTRAINT CK_YeuCauHuyVe_soTien CHECK (soTienHoan >= 0 AND soTienHoan <= soTienVe),
        CONSTRAINT CK_YeuCauHuyVe_trangThai CHECK (trangThai IN ('ChoHoanTien', 'DaHoanTien', 'TuChoi')),
        CONSTRAINT CK_YeuCauHuyVe_xuLy CHECK (trangThai = 'ChoHoanTien' OR xuLyLuc IS NOT NULL),
        CONSTRAINT CK_YeuCauHuyVe_giaoDich CHECK (trangThai <> 'DaHoanTien' OR maGiaoDichHoan IS NOT NULL),
        INDEX IX_YeuCauHuyVe_nguoiDung (nguoiDungId, id),
        INDEX IX_YeuCauHuyVe_trangThai (trangThai, id)
    );

-- Hỗ trợ khóa phạm vi lượt đi theo từng vé khi hủy trong giao dịch serializable.
IF NOT EXISTS (SELECT 1 FROM sys.indexes
               WHERE object_id = OBJECT_ID(N'dbo.LuotDi') AND name = 'IX_LuotDi_ve_trangThai')
    CREATE INDEX IX_LuotDi_ve_trangThai ON dbo.LuotDi (veId, trangThai);

COMMIT TRANSACTION;
