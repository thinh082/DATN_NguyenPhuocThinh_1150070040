# Bổ sung unit test – 08/12/2026

Kết quả chạy (bằng chứng trong `context/ket_qua_kiem_thu/`):
- Server (`cd Server.Tests && dotnet test -c Release`): **174/174 đạt** – `Server_2026-12-08.trx`.
- Client (`cd Client && node --test tests/*.test.mjs`): **24/24 đạt** – `Client_2026-12-08.tap`.
- Admin (`cd Admin && npm test`): **6/6 đạt**.
- Tổng: **204 ca, 204 đạt**. (Trước khi bổ sung: Server 57/60, Client 9, Admin 6.)

## Unit test mới (không dùng CSDL)
| File | Hàm được kiểm thử | Số ca | Nội dung |
|---|---|---:|---|
| `Server.Tests/UnitTests/MatMaUnitTests.cs` | `MatMaService.TinhMaTotp`, `TinhBuocThoiGian`, `TinhSoGiayConLai`, `XacThucMaTotp`, `KySoDuLieu`, `XacThucChuKy`, `MaHoaAes`, `GiaiMaAes`, `PhaiSinhBiMatTotp` | 37 | 6 vector RFC 6238 (HMAC-SHA256, 8 số); biên chu kỳ 30 s; cửa sổ dung sai T±1 nhận, T±2 từ chối; mã sai/sai độ dài/bí mật khác; ECDSA P-256 hợp lệ, sửa dữ liệu, sửa chữ ký, sai khóa công khai, khóa hỏng; AES-256-GCM khứ hồi, sai khóa, khóa ≠ 32 byte, bản mã quá ngắn; HKDF khóa gốc ≠ 32 byte |
| `Server.Tests/UnitTests/OfflineQrValidationUnitTests.cs` | `OfflineQrValidationService.Check` | 25 | Từng mã lý do: HOP_LE (kèm bước TOTP), bước ±30 s hợp lệ, SAI_TOTP (±60 s, 1 giờ, mã sai), QR_KHONG_HOP_LE (8 dạng sai + quá 4096 ký tự + mã vé khác), VE_HET_HAN (trước hiệu lực, đúng mốc hết hạn, sau hết hạn), SAI_TUYEN, vé không gắn tuyến, SAI_CHU_KY (base64 lỗi, chữ ký sửa, dữ liệu sửa) |
| `Server.Tests/UnitTests/GiaVungHuyVeUnitTests.cs` – `GiaVungUnitTests` | `GiaVung.TinhVung`, `TinhBac`, `TinhMienGiam` | 29 | Công thức vùng (61-3: 9 mốc 3 mức; 60-2: 4 mốc 5 mức → vùng 1,2,4,5; 1 mốc; 1 mức), mốc đầu vùng 1 / mốc cuối vùng N / không giảm, tham số sai; bậc = vùng xuống − vùng lên + 1; miễn giảm theo tỷ lệ, làm tròn, biểu giá 0đ |
| `…` – `HuyVeUnitTests` | `VeService.tinhDieuKienHuy` | 17 | Hợp lệ hoàn 90%; tính trên số thực trả sau miễn giảm; mốc 0/14/15/16/120 phút; đã có lượt đi; phanTramHoan NULL; thực trả 0đ; ThuHoi/TamKhoa; hết hạn; % 0/50/100; tiền hoàn không vượt số thực trả khi làm tròn |
| `…` – `CheSoUnitTests` | `SoatVeService.CheSo` | 6 | Che CCCD `079*****1234`, SĐT `090*****67`, cắt khoảng trắng, chuỗi ngắn, rỗng, null |
| `Client/tests/soatVeOffline.cases.test.mjs` | `xacThucNgoaiTuyen` (app soát vé) | 15 | HOP_LE, bước ±30 s, SAI_TOTP, 10 dạng QR_KHONG_HOP_LE, GOI_HET_HAN, KHONG_CO_DU_LIEU, VE_BI_KHOA, SAI_CHU_KY (khóa hỏng), SAI_DU_LIEU, VE_HET_HAN, SAI_TUYEN, SAI_PHAM_VI, DA_SU_DUNG (vé lượt, vé tháng cùng bước, thẻ miễn phí cùng chuyến) |

## Thay đổi code phục vụ kiểm thử (không đổi hành vi)
- Thêm `Server/Services/GiaVung.cs` (tách công thức vùng/bậc/miễn giảm); `VeService.tinhGiaChang` gọi lại hàm này. `TinhVung` cùng công thức với `Server/Database/tools/sinh_moc_gia_vung.py`.
- `VeService.tinhDieuKienHuy`, `SoatVeService.CheSo`: `private` → `internal`; `Server.csproj` thêm `InternalsVisibleTo Server.Tests`.
- `Server.Tests/AssemblyInfo.cs`: tắt chạy song song vì test tích hợp dùng chung SQL Server thật (đã gặp deadlock giữa giao dịch serializable khi chạy song song).

## Sửa 3 test cũ bị lỗi (lỗi của test, không phải của hệ thống)
- `CacheAndFallbackTests` (2 ca): khóa cache cũ → khóa hiện tại có hậu tố ngày (`tuyen-xe:tat-ca:yyyyMMdd`, `bieu-gia-vung-hoan:0:tat-ca:yyyyMMdd`).
- `MockPaymentAndOrderTests` (2 chỗ chọn biểu giá): chỉ chọn biểu giá có thực thu > 0 (CHECK `CK_ThanhToan_soTien` yêu cầu số tiền > 0).
