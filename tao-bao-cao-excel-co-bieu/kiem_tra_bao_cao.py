"""Mở lại file báo cáo vừa tạo để kiểm tra, không tin vào lời in ra:
mỗi biểu đồ có lấy đủ dòng không, tổng doanh thu ở mọi nơi có khớp không."""
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import pandas as pd

import cau_hinh as CH

FILE = Path(sys.argv[1])
thang = re.search(r"\d{4}-\d{2}", FILE.name).group()
T = f"T{thang[5:]}/{thang[:4]}"
C = "{http://schemas.openxmlformats.org/drawingml/2006/chart}"


def dong(x):                                   # triệu đồng -> "1.234.000 đồng"
    return f"{round(x * 1e6):,} đồng".replace(",", ".")


wb = pd.read_excel(FILE, sheet_name=None)
print(f"Đọc lại {FILE.name}:")
ds = [f"{ten} {len(b)} dòng" for ten, b in wb.items()]
print("  " + " · ".join(ds[:3]))
print("  " + " · ".join(ds[3:]))

print("Vùng dữ liệu của từng biểu đồ (đọc từ file, không phải từ code):")
thieu = 0
with zipfile.ZipFile(FILE) as z:
    for f in sorted(x for x in z.namelist() if x.startswith("xl/charts/chart")):
        ct = ET.fromstring(z.read(f)).find(f".//{C}val//{C}f").text
        sheet, a, b = re.match(r"'?(.+?)'?!\$\w+\$(\d+):\$\w+\$(\d+)",
                               ct).groups()
        co, can = int(b) - int(a) + 1, len(wb[sheet])
        thieu += co != can
        print(f"  {sheet:<10} {ct.split('!')[1]:<10} lấy {co}/{can} dòng  "
              + ("OK" if co == can else "THIẾU DÒNG"))

dh = wb["Đơn hàng"]
goc = pd.read_csv(Path(CH.THU_MUC_VAO) / CH.MAU_TEN_FILE.format(thang=thang),
                  encoding="utf-8-sig")
tinh = lambda d: d.loc[~d["Trạng thái"].isin(CH.BO_QUA_TRANG_THAI),
                       "Thành tiền"].sum() / 1e6
tong = {"Sheet Tóm tắt": wb["Tóm tắt"].set_index("Chỉ số")
        .loc["Doanh thu (triệu đồng)", T],
        "Sheet Nhóm hàng": wb["Nhóm hàng"][T].sum(),
        "Sheet Nhân viên": wb["Nhân viên"][T].sum(),
        "Sheet Đơn hàng": tinh(dh),
        "File CSV gốc": tinh(goc)}
print(f"Doanh thu {T} ở 5 nơi:")
for ten, v in tong.items():
    print(f"  {ten:<17}{dong(v):>22}")
lech = max(tong.values()) - min(tong.values())
print("Kết luận: " + ("5 nơi khớp nhau từng đồng" if lech < 1e-6 else
                      f"LỆCH {dong(lech)}, xem lại")
      + (f" · {thieu} biểu đồ thiếu dòng" if thieu else " · biểu đồ đủ dòng"))
