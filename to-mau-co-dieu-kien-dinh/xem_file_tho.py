"""Mở file gốc bằng openpyxl, xem nó đang 'trần' đến mức nào."""
from openpyxl import load_workbook

ws = load_workbook("cong_no_T11_2026.xlsx").active
print(f"Sheet {ws.title}: {ws.max_row} dòng x {ws.max_column} cột")
print(f"Cố định dòng/cột : {ws.freeze_panes}")
print(f"Nút lọc          : {ws.auto_filter.ref}")
print(f"Luật tô màu      : {len(ws.conditional_formatting)}")
print(f"Phông dòng đầu   : đậm = {ws['A1'].font.b}")
print("Dòng 2, giá trị thật và kiểu hiển thị:")
for o in ws[2]:
    ten = ws.cell(1, o.column).value
    print(f"  {ten:<15}{str(o.value)[:19]:<21}{o.number_format}")
