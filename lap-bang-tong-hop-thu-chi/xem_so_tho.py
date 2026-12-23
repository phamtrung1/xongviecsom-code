"""Mở sổ quỹ ra xem y nguyên, chưa làm sạch gì cả."""
from datetime import datetime

from openpyxl import load_workbook

wb = load_workbook("so_quy_2026.xlsx")
print("Các sheet:", ", ".join(wb.sheetnames))
print()


def hien(o, rong):
    if o is None:
        chu = ""
    elif isinstance(o, datetime):
        chu = o.strftime("%d/%m/%Y")        # ô ngày thật
    elif isinstance(o, str):
        chu = '"' + (o if len(o) <= rong - 3 else o[:rong - 4] + "…") + '"'
    else:
        chu = str(o)                         # ô số thật
    return chu.ljust(rong)


ws = wb["T03"]
print("Sheet T03, 12 dòng đầu (\"...\" là ô chữ, không nháy là ô số):")
for i, dong in enumerate(ws.iter_rows(values_only=True, max_row=12), start=1):
    o = list(dong) + [None] * (6 - len(dong))
    if all(x is None for x in o[1:]):          # dòng tiêu đề chỉ có 1 ô
        print(f"{i:>2} " + hien(o[0], 40).rstrip() if o[0] else f"{i:>2}")
        continue
    print(f"{i:>2} " + hien(o[0], 12) + hien(o[1], 8) + hien(o[2], 21)
          + hien(o[3], 12) + hien(o[4], 12) + hien(o[5], 11))
print()

print("Dòng tên cột của từng sheet tháng:")
for ten in wb.sheetnames[:6]:
    for i, dong in enumerate(wb[ten].iter_rows(values_only=True), start=1):
        if dong[0] in ("Ngày", "Ngày tháng"):
            print(f"  {ten} (dòng {i}): " + "|".join(map(str, dong)))
            break
