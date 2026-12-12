"""Ô công thức: Python đọc GIÁ TRỊ ĐÃ LƯU, không tự tính lại công thức."""
import pandas as pd
from openpyxl import load_workbook

FILE = "du_lieu/chi_phi_2026.xlsx"

cong_thuc = load_workbook(FILE)["Tổng hợp"]
gia_tri = load_workbook(FILE, data_only=True)["Tổng hợp"]
print("Sheet 'Tổng hợp', 3 dòng đầu:")
print(f"  {'Ô':<4}{'Công thức':<24}{'Giá trị đã lưu (data_only)'}")
for dong in range(2, 5):
    o = f"B{dong}"
    print(f"  {o:<4}{str(cong_thuc[o].value):<24}{gia_tri[o].value}")

bang = pd.read_excel(FILE, sheet_name="Tổng hợp")
so_trong = bang["Tổng chi (đ)"].isna().sum()
print(f"pandas đọc cột 'Tổng chi (đ)': {so_trong}/{len(bang)} ô trống (NaN)")
print("Lý do: file này do Python ghi, chưa từng được Excel mở để tính và lưu.")
