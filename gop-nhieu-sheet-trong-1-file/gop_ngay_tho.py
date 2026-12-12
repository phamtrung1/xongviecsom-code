"""Cách gộp 'ngây thơ': đọc mọi sheet rồi nối thẳng, xem chuyện gì xảy ra."""
import pandas as pd

from quy_tac import so_vn

FILE = "du_lieu/chi_phi_2026.xlsx"

tat_ca = pd.read_excel(FILE, sheet_name=None)   # dict: tên sheet -> bảng
print(f"sheet_name=None: pandas đọc {len(tat_ca)} sheet, kể cả sheet ẩn")
gop = pd.concat(tat_ca.values(), ignore_index=True)
print(f"Nối thẳng: {len(gop)} dòng x {len(gop.columns)} cột")

ten_cot = [str(c) for c in gop.columns]
tieu_de = [c for c in ten_cot if c.startswith("SỔ CHI PHÍ")]
unnamed = [c for c in ten_cot if c.startswith("Unnamed")]
print(f"  {len(tieu_de)} cột mang tên dòng tiêu đề 'SỔ CHI PHÍ ... THÁNG ..'")
print(f"  {len(unnamed)} cột tên 'Unnamed: ...' chứa dữ liệu bị lệch cột")
for nhom in ["Ngày", "Số"]:
    cung = [c for c in ten_cot if c.startswith(nhom) and c not in tieu_de]
    print(f"  Cột bắt đầu bằng '{nhom}': " + " | ".join(cung))
print("  'Thành tiền' và 'Số tiền (đ)' thành hai cột tiền riêng")
print(f"Dòng trống hoàn toàn: {gop.isna().all(axis=1).sum()}")

tien = sum(pd.to_numeric(gop[c], errors="coerce").sum()
           for c in ["Số tiền (đ)", "Thành tiền"])
print(f"Cộng 2 cột tiền: {so_vn(tien)} đ")
