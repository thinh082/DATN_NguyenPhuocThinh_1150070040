/*
  SmartBus - Cau hinh cong thanh toan (VNPAY sandbox).
  - Bang CauHinhCongThanhToan: ma website (vnp_TmnCode), URL thanh toan, Return URL, IPN URL.
  - Chuoi bi mat tao checksum (vnp_HashSecret) chi luu dang ma hoa AES-256-GCM (biMatMaHoa).
    Gia tri duoc may chu nap tu cau hinh bi mat (.NET user-secrets: VnPay:*) khi khoi dong;
    KHONG ghi chuoi bi mat vao script nay hay vao git.
  Script idempotent.
*/
SET NOCOUNT ON;
SET QUOTED_IDENTIFIER ON;
GO

IF OBJECT_ID(N'dbo.CauHinhCongThanhToan', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.CauHinhCongThanhToan (
        id int IDENTITY(1,1) CONSTRAINT PK_CauHinhCongThanhToan PRIMARY KEY,
        maCong varchar(30) NOT NULL CONSTRAINT UQ_CauHinhCongThanhToan_maCong UNIQUE,
        maWebsite varchar(20) NOT NULL,
        urlThanhToan nvarchar(300) NOT NULL,
        urlTraVe nvarchar(300) NOT NULL,
        urlIpn nvarchar(300) NULL,
        biMatMaHoa varbinary(512) NOT NULL,
        phienBanApi varchar(10) NOT NULL DEFAULT '2.1.0',
        moiTruong varchar(10) NOT NULL DEFAULT 'Sandbox',
        trangThai bit NOT NULL DEFAULT 1,
        ngayCapNhat datetime2(3) NOT NULL DEFAULT SYSUTCDATETIME(),
        CONSTRAINT CK_CauHinhCongThanhToan_moiTruong CHECK (moiTruong IN ('Sandbox', 'Production')),
        CONSTRAINT CK_CauHinhCongThanhToan_url CHECK (urlThanhToan LIKE 'https://%' AND urlTraVe LIKE 'http%')
    );
END
GO
