"""Mở lại file báo cáo bằng openpyxl để chắc nó đúng như mong đợi."""
from openpyxl import load_workbook

wb = load_workbook("doi_soat_cod.xlsx")
for ws in wb.worksheets:
    print(f"Sheet {ws.title!r}: {ws.max_row - 1} dòng dữ liệu, "
          f"{ws.max_column} cột")

ws = wb["Cần xử lý"]
tieu_de = [o.value for o in ws[1]]
k = tieu_de.index("Kết quả")
dem = {}
for hang in ws.iter_rows(min_row=2, values_only=True):
    dem[hang[k]] = dem.get(hang[k], 0) + 1
print("Sheet 'Cần xử lý' theo nhóm:")
for nhom, so in dem.items():
    print(f"  {nhom:<22} {so:>3}")

ct = wb["Chi tiết"]
cot = {o.value: o.column for o in ct[1]}
o = ct.cell(2, cot["Tiền COD"])
print(f"Ô {o.coordinate}: giá trị {o.value}, định dạng {o.number_format!r}")
tong = sum(h[cot["Thực trả"] - 1] or 0
           for h in ct.iter_rows(min_row=2, values_only=True))
tong += sum(h[tieu_de.index("Thực trả")] for h in ws.iter_rows(
    min_row=2, values_only=True) if h[k] == "Trùng dòng")
print(f"Thực trả cộng lại từ file: {tong:,.0f} đồng".replace(",", "."))
