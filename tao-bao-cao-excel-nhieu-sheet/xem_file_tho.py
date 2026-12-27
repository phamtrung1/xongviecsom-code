"""Mở file thô ra xem: có bao nhiêu sheet, thứ tự tab, có liên kết nào chưa."""
from openpyxl import load_workbook

wb = load_workbook("bao_cao_tho.xlsx")
print(f"File bao_cao_tho.xlsx có {len(wb.sheetnames)} sheet:")
so_lk = 0
for vi_tri, ws in enumerate(wb.worksheets, start=1):
    for dong in ws.iter_rows():
        so_lk += sum(1 for o in dong if o.hyperlink)
    print(f"  tab {vi_tri}: {ws.title:<17} vùng {ws.dimensions}")
print(f"Số liên kết nội bộ trong file: {so_lk}")
print(f"Sheet đang mở đầu tiên: {wb.active.title}")
