"""Cách ngây thơ: cắt theo dấu cách, chữ 1 = họ, chữ 2 = tên đệm, chữ 3 = tên."""
import csv
from collections import Counter

from openpyxl import load_workbook

ws = load_workbook("nhan_vien.xlsx")["Nhân sự"]
goc = {r[0]: r[1] for r in ws.iter_rows(min_row=2, values_only=True)}
dap_an = list(csv.DictReader(open("dap_an.csv", encoding="utf-8")))

tong, dung, sai = Counter(), Counter(), []
for d in dap_an:
    if d["Cần xem lại"] == "1":
        continue                                  # bỏ 3 dòng lạ, chỉ chấm dòng thường
    p = goc[d["Mã NV"]].split(" ") + ["", "", ""]  # cắt theo từng dấu cách như Text to Columns
    ra = (p[0], p[1], p[2])
    can = (d["Họ"], d["Tên đệm"], d["Tên"])
    n = len(" ".join(can).split())
    tong[n] += 1
    if ra == can:
        dung[n] += 1
    elif len(sai) < 3:
        sai.append((goc[d["Mã NV"]], ra))

print(f"Cách ngây thơ: đúng {sum(dung.values())}/{sum(tong.values())} dòng thường")
for n in sorted(tong):
    print(f"  Tên {n} chữ: đúng {dung[n]}/{tong[n]}")
print("Ví dụ sai (họ | tên đệm | tên):")
for g, ra in sai:
    print(f"  {g.strip()!r} -> {' | '.join(ra)}")
