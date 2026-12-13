"""Đối chiếu file đã tách với đáp án. Thêm họ kép mới bằng tham số dòng lệnh.
Ví dụ: python kiem_tra.py "Tôn Nữ" """
import csv
import sys

from openpyxl import load_workbook

import tach_ten

for ho_kep in sys.argv[1:]:
    tach_ten.HO_KEP.add(ho_kep.lower())
print("Danh sách họ kép:", ", ".join(sorted(tach_ten.HO_KEP)))

ws = load_workbook("nhan_vien.xlsx")["Nhân sự"]
goc = {r[0]: r[1] for r in ws.iter_rows(min_row=2, values_only=True)}
dung, tong, co_dung, co_tong, sai = 0, 0, 0, 0, []
for d in csv.DictReader(open("dap_an.csv", encoding="utf-8")):
    ho, dem, ten, ghi_chu = tach_ten.tach_ho_ten(goc[d["Mã NV"]])
    if d["Cần xem lại"] == "1":
        co_tong += 1
        co_dung += bool(ghi_chu)
        continue
    tong += 1
    ra, can = (ho, dem, ten), (d["Họ"], d["Tên đệm"], d["Tên"])
    if ra == can:
        dung += 1
    else:
        sai.append((d["Mã NV"], goc[d["Mã NV"]], ra, can))

print(f"Dòng thường: đúng {dung}/{tong}")
print(f"Dòng lạ được gắn cờ: {co_dung}/{co_tong}")
for ma, g, ra, can in sai:
    print(f"  Sai {ma} {g!r}")
    print("    ra   :", " | ".join(ra))
    print("    đúng :", " | ".join(can))
