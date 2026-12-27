"""Thử chèn 2 dòng vào đầu sheet có công thức, xem công thức còn đúng không."""
from openpyxl import load_workbook

wb = load_workbook("bao_cao_tho.xlsx")
ws = wb["Tổng hợp tháng"]
print("Trước khi chèn: dòng Cộng quý 3 ở dòng 5")
print(f"  B5 = {ws['B5'].value}  (cộng Tháng 7, 8, 9)")

ws.insert_rows(1, 2)
print("Sau khi chèn 2 dòng: dòng Cộng quý 3 xuống dòng 7")
print(f"  B7 = {ws['B7'].value}  <- công thức không đổi theo")
for dong in (2, 3, 4):
    gia_tri = ws.cell(row=dong, column=1).value
    print(f"  A{dong}: {gia_tri!r}")
thieu = [ws.cell(row=d, column=1).value for d in (5, 6)]
print(f"Bị bỏ ngoài SUM: {', '.join(thieu)}")
