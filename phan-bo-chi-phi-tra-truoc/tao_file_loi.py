"""Giả lập sổ theo dõi bị nhập sai vài ô, lưu thành file riêng."""
from openpyxl import load_workbook

wb = load_workbook("du_lieu/so_theo_doi_cptt.xlsx")
ws = wb.active
sua = [(6, 6, None, "Số tháng PB bị xóa trống"),
       (10, 7, "13/2026", "Tháng bắt đầu PB gõ thành 13/2026"),
       (14, 5, "12,5 triệu", "Số tiền gõ thành chữ \"12,5 triệu\""),
       (19, 8, 999_000_000, "Lũy kế gõ thừa số, lớn hơn số tiền")]
for dong, cot, gia_tri, mo_ta in sua:
    ws.cell(dong, cot).value = gia_tri
    print(f"  Dòng {dong} ({ws.cell(dong, 1).value}): {mo_ta}")
FILE = "du_lieu/so_theo_doi_cptt_loi.xlsx"
wb.save(FILE)
print(f"Đã lưu {FILE} với {len(sua)} ô nhập sai")
