"""Sinh script 14 (danh mục tỉnh/thành và phường/xã toàn quốc, 2 cấp) từ danh mục cư trú trong tools/data."""
import json
from pathlib import Path

DATABASE = Path(__file__).resolve().parents[1]
DATA = Path(__file__).resolve().parent / "data"
OUTPUT = DATABASE / "14_phuong_xa_toan_quoc.sql"
BATCH = 500

# Bản ghi lỗi trong nguồn: mã giả / thiếu mã thì bỏ qua, tên gõ sai thì sửa.
SKIP_MA = {"99999"}
FIX_TEN = {"19813": "Phường Thủy Xuân"}
LOAI_XA = (("Phường ", "phường"), ("Xã ", "xã"), ("Đặc khu ", "đặc khu"))


def sql_text(value):
    return "N'" + value.replace("'", "''") + "'"


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8-sig"))


def loai_xa(ten):
    return next(loai for prefix, loai in LOAI_XA if ten.startswith(prefix))


def main():
    tinh = load("DM_TinhCuTru_2.json")
    xa = load("DM_XaCuTru_2.json")
    id_to_ma = {t["id"]: int(t["ma"]) for t in tinh}
    tinh_rows = sorted(
        (int(t["ma"]), t["ten"].strip(), "thành phố trung ương" if t["ten"].startswith("Thành phố ") else "tỉnh")
        for t in tinh if t["active"]
    )
    xa_rows, bo_qua = [], []
    for x in xa:
        if not x["active"] or not x.get("ma") or x["ma"] in SKIP_MA:
            bo_qua.append(x)
            continue
        ten = FIX_TEN.get(x["ma"], x["ten"].strip())
        xa_rows.append((int(x["ma"]), ten, loai_xa(ten), id_to_ma[x["idtinh"]]))
    xa_rows.sort()
    assert len({r[0] for r in xa_rows}) == len(xa_rows), "trùng mã phường/xã"

    out = [
        "-- 14. Danh muc tinh/thanh va phuong/xa toan quoc (2 cap, sau sap xep don vi hanh chinh 01/07/2025).",
        "-- Nguon: danh muc cu tru DM_TinhCuTru_2.json, DM_XaCuTru_2.json (Server/Database/tools/data).",
        "-- File sinh tu dong boi Server/Database/tools/sinh_phuong_xa_toan_quoc.py, khong sua tay.",
        f"-- {len(tinh_rows)} tinh/thanh, {len(xa_rows)} phuong/xa. Chi them moi/cap nhat, chay lai nhieu lan khong loi, khong xoa du lieu.",
        "SET NOCOUNT ON;",
        "SET XACT_ABORT ON;",
        "GO",
        "",
        "MERGE dbo.TinhThanh AS t USING (VALUES",
        ",\n".join(f"    ({ma}, {sql_text(ten)}, {sql_text(loai)})" for ma, ten, loai in tinh_rows),
        ") AS s(ma, ten, loai) ON t.ma = s.ma",
        "WHEN MATCHED THEN UPDATE SET ten = s.ten, loai = s.loai",
        "WHEN NOT MATCHED THEN INSERT (ma, ten, loai) VALUES (s.ma, s.ten, s.loai);",
        "GO",
        "",
        "IF OBJECT_ID(N'tempdb..#PhuongXa') IS NOT NULL DROP TABLE #PhuongXa;",
        "CREATE TABLE #PhuongXa (ma int NOT NULL PRIMARY KEY, ten nvarchar(100) NOT NULL, loai nvarchar(30) NOT NULL, maTinhThanh int NOT NULL);",
    ]
    for i in range(0, len(xa_rows), BATCH):
        out.append("INSERT INTO #PhuongXa (ma, ten, loai, maTinhThanh) VALUES")
        out.append(",\n".join(f"    ({ma}, {sql_text(ten)}, {sql_text(loai)}, {tinh_ma})" for ma, ten, loai, tinh_ma in xa_rows[i:i + BATCH]) + ";")
    out += [
        "",
        "MERGE dbo.PhuongXa AS t USING #PhuongXa AS s ON t.ma = s.ma",
        "WHEN MATCHED AND (t.ten <> s.ten OR t.loai <> s.loai OR t.maTinhThanh <> s.maTinhThanh)",
        "    THEN UPDATE SET ten = s.ten, loai = s.loai, maTinhThanh = s.maTinhThanh",
        "WHEN NOT MATCHED THEN INSERT (ma, ten, loai, maTinhThanh) VALUES (s.ma, s.ten, s.loai, s.maTinhThanh);",
        "DROP TABLE #PhuongXa;",
        "GO",
        "",
    ]
    OUTPUT.write_text("\n".join(out), encoding="utf-8-sig")
    print(f"{OUTPUT.name}: {len(tinh_rows)} tinh/thanh, {len(xa_rows)} phuong/xa, bo qua {len(bo_qua)}: "
          + ", ".join(f"{x['ten']} (ma={x.get('ma')})" for x in bo_qua))


if __name__ == "__main__":
    main()
