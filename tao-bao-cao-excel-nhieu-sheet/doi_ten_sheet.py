"""Thử đổi tên một sheet bằng code rồi lưu sang file khác."""
from openpyxl import load_workbook

wb = load_workbook("bao_cao_quy_3.xlsx")
wb["Doanh thu"].title = "Doanh thu Q3"
wb.save("bao_cao_doi_ten.xlsx")
print("Đã đổi tên sheet 'Doanh thu' thành 'Doanh thu Q3'")
print(f"File bao_cao_doi_ten.xlsx có {len(wb.sheetnames)} sheet:")
for i in range(0, len(wb.sheetnames), 3):
    print("  " + " · ".join(wb.sheetnames[i:i + 3]))
