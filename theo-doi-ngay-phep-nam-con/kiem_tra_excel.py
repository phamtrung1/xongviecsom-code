"""Mở lại file báo cáo bằng openpyxl để kiểm tra những gì đã ghi."""
from openpyxl import load_workbook

wb = load_workbook("bao_cao_phep_2026.xlsx")
for ws in wb.worksheets:
    so_dong = sum(1 for (o,) in ws.iter_rows(2, max_col=2, min_col=2,
                                            values_only=True) if o)
    print(f"Sheet {ws.title!r}: {so_dong} dòng dữ liệu, "
          f"cố định dòng {ws.freeze_panes}, lọc {ws.auto_filter.ref}")
th = wb["Tổng hợp"]
print("Ô I2 (Còn lại):", th["I2"].value, "| định dạng", th["G2"].number_format)
for vung, quy_tac in th.conditional_formatting._cf_rules.items():
    for q in quy_tac:
        print(f"Tô màu {vung.sqref}: {q.operator} {q.formula[0]}")
print("Ghi chú cuối bảng:", th.cell(th.max_row, 1).value.split(". ")[1])
