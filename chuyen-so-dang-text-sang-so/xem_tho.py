"""Mở file gốc, xem y nguyên từng ô là SỐ hay CHỮ (chưa sửa gì)."""
from pathlib import Path

from openpyxl import load_workbook

ws = load_workbook("du_lieu/ban_hang_T11_2026.xlsx").active
print("ban_hang_T11_2026.xlsx, 8 dòng đầu ('...' là ô chữ):")
print(f"  {'Dòng':<5}{'Số lượng':>12}{'Đơn giá':>12}{'Thành tiền':>20}")
for r in ws.iter_rows(min_row=2, max_row=9):
    o = [r[4].value, r[5].value, r[6].value]
    hien = [repr(v) if isinstance(v, str) else str(v) for v in o]
    print(f"  {r[0].row:<5}{hien[0]:>12}{hien[1]:>12}{hien[2]:>20}")
so = chu = 0
for (o,) in ws.iter_rows(min_row=2, min_col=7, max_col=7):
    so, chu = (so + 1, chu) if o.data_type == "n" else (so, chu + 1)
print(f"Cột Thành tiền: {so} ô số, {chu} ô chữ")

print("nhap_kho_T11_2026.csv, 4 dòng đầu (CSV: mọi ô đều là chữ):")
dong = Path("du_lieu/nhap_kho_T11_2026.csv").read_text(
    encoding="utf-8-sig").splitlines()
for d in dong[:5]:
    print("  " + d.split(",", 2)[2][:74])
