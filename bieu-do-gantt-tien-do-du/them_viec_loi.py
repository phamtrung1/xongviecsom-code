"""Mô phỏng tình huống hay gặp: có người thêm một dòng việc nhập sai."""
from openpyxl import load_workbook

wb = load_workbook("cong_viec.xlsx")
ws = wb["Công việc"]
ws.append(["T15", "Chụp ảnh khai trương", "Thảo", "vài ngày", "T14, T99",
           None, 0])
wb.save("cong_viec.xlsx")
print(f"Đã thêm dòng {ws.max_row}: T15, số ngày 'vài ngày', làm sau T99")
