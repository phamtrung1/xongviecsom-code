"""Xem file gốc trước khi gộp: có những sheet nào, ẩn hay hiện, bảng ở đâu."""
from collections import Counter

import pandas as pd
from openpyxl import load_workbook

from quy_tac import TEN_COT, khoa, tim_dong_tieu_de

FILE = "du_lieu/chi_phi_2026.xlsx"

wb = load_workbook(FILE)
print(f"=== {FILE}: {len(wb.sheetnames)} sheet ===")
print(f"{'#':>2}  {'Tên sheet':<16}{'Trạng thái':<12}{'Số dòng':>7}  Dòng tên cột")
kieu_cot = Counter()
for so, ws in enumerate(wb.worksheets, start=1):
    tho = pd.read_excel(FILE, sheet_name=ws.title, header=None)
    i = tim_dong_tieu_de(tho)
    if i is None:
        vi_tri = "không có"
    else:
        vi_tri = f"dòng {i + 1}"
        cot = [str(o) for o in tho.iloc[i] if TEN_COT.get(khoa(o))]
        kieu_cot[" | ".join(cot)] += 1
    trang_thai = "ẨN" if ws.sheet_state != "visible" else "hiện"
    print(f"{so:>2}  {repr(ws.title):<16}{trang_thai:<12}{ws.max_row:>7}  "
          f"{vi_tri}")

print(f"=== {len(kieu_cot)} kiểu dòng tên cột ===")
for kieu, dem in kieu_cot.most_common():
    print(f"  {dem} sheet: {kieu}")
