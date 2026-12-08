"""Regenerate the seed block in script 10 from the workbook at the repo root."""
import re
from collections import defaultdict
from pathlib import Path

from openpyxl import load_workbook

DATABASE = Path(__file__).resolve().parents[1]
CODES = "05 60-1 60-2 60-3 60-5 60-7 61-05 61-7 62-1 62-2 62-5 62-6 62-7 62-8 62-9 62-10 62-11 63-1 70-1 70-2 70-5 72-1 DL03 DL04".split()
EXCLUDED_FEES = {"60-1", "60-3", "60-5", "60-7"}
PRICE = re.compile(r"Vé lượt không trợ giá(?: \([^)]*\))?:\s*([\d ,]+)\s*VN[ĐD]", re.I)
START = "-- BEGIN GENERATED SEED"
END = "-- END GENERATED SEED"


def sql_text(value):
    return "N'" + value.replace("'", "''") + "'"


def rows(workbook, sheet):
    values = workbook[sheet].values
    columns = next(values)
    return (dict(zip(columns, row)) for row in values)


def main():
    workbook = load_workbook(DATABASE.parents[1] / "word/xe_buyt_tphcm_2025.xlsx", read_only=True, data_only=True)
    routes = {row["maTuyen"]: row for row in rows(workbook, "Tuyen")}
    points = defaultdict(list)
    for row in rows(workbook, "LoTrinh"):
        if row["maTuyen"] in CODES:
            points[row["maTuyen"], row["chieu"]].append((row["thuTu"], row["tenDiem"]))
    fares, markers = [], []
    print("| Tuyến | Mốc Di | Mốc Ve | Số mức áp dụng | Mức áp dụng (đ) | Ghi chú |")
    print("|---|---:|---:|---:|---|---|")
    for code in CODES:
        route = routes.get(code, {})
        levels = {int(re.sub(r"\D", "", fare)) for fare in PRICE.findall(route.get("ghiChu") or "")}
        if code in EXCLUDED_FEES:
            levels.discard(7000)
        if not levels and route.get("giaVeLuot"):
            levels.add(int(route["giaVeLuot"]))
        if code == "62-8":
            assert levels == {8000, 12000, 18000}
        note = ""
        if code == "DL03":
            levels, note = {max(levels)}, "Đồng giá du lịch"
        elif code == "DL04":
            note = "Đồng giá, một mức, Excel chỉ có vòng Di"
        elif len(levels) == 1:
            note = "Đồng giá, chỉ một mức"
        elif code == "60-2":
            note = "4 mốc mỗi chiều, bỏ qua vùng 3, rút gọn tên Quốc lộ 1"
        elif code == "72-1":
            note = "Tên lộ trình Ve trong DB ghi chiều Di"
        elif code == "61-05":
            note = "Bến xe khách Bình Dương (Excel) ↔ Thủ Dầu Một (DB)"
        count = len(levels)
        if count > 1 and not any(len(points[code, direction]) >= 2 for direction in ("Di", "Ve")):
            levels, count, note = {max(levels)}, 1, "Đồng giá, thiếu mốc"
        for tier, price in enumerate(sorted(levels), 1):
            fares.append(f"('{code}', {tier}, {price})")
        for direction in ("Di", "Ve"):
            ordered = sorted(points[code, direction])
            if code in {"DL03", "DL04"}:
                continue
            for i, (position, name) in enumerate(ordered):
                if code == "72-1" and i == 0:
                    name = name.split(":", 1)[-1].strip()
                if len(name) > 200:
                    name = name[:199].rsplit(" ", 1)[0] + "…"
                span = len(ordered) - 1
                zone = 1 + (2 * i * (count - 1) + span) // (2 * span) if span else 1
                markers.append(f"('{code}', '{direction}', {position}, {sql_text(name)}, {zone})")
        price_list = " / ".join(f"{price:,}".replace(",", ".") for price in sorted(levels))
        print(f"| {code} | {len(points[code, 'Di'])} | {len(points[code, 'Ve'])} | {count} | {price_list} | {note} |")

    script = DATABASE / "10_gia_ve_theo_chang.sql"
    original = script.read_text(encoding="utf-8")
    before, after = original.split(START)[0], original.split(END)[1]
    seed = "INSERT INTO @Gia VALUES\n    " + ",\n    ".join(fares) + ";\n\n"
    seed += "INSERT INTO @Moc VALUES\n    " + ",\n    ".join(markers) + ";\n"
    script.write_text(f"{before}{START}\n{seed}{END}{after}", encoding="utf-8")


if __name__ == "__main__":
    main()
