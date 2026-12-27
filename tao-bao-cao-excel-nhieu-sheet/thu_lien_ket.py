"""Thử các hàm liên kết với vài tên sheet khó, và 3 cách gắn liên kết."""
from openpyxl import Workbook, load_workbook
from openpyxl.worksheet.hyperlink import Hyperlink

from lien_ket import dia_chi, tach_dia_chi, ten_hop_le

print("Địa chỉ đích:")
for ten in ["Doanh thu", "Báo cáo Q3's"]:
    print(f"  {ten:<14} -> {dia_chi(ten)}")

print("Kiểm tra tên sheet:")
for ten in ["Công nợ phải thu", "Thu/Chi", "A" * 32, "'Tồn kho"]:
    ly_do = ten_hop_le(ten)
    nhan = ten if len(ten) < 20 else f"{len(ten)} chữ A"
    print(f"  {nhan:<18} -> {ly_do or 'hợp lệ'}")

print("Tách địa chỉ:", tach_dia_chi("'Báo cáo Q3''s'!B7"))

wb = Workbook()
a = wb.active
a.title = "Sheet A"
b = wb.create_sheet("Sheet B")
# Cách 1: đối tượng Hyperlink có location (liên kết nội bộ thật)
a["A1"].value = "Cách 1"
a["A1"].hyperlink = Hyperlink(ref="A1", location=dia_chi("Sheet B"))
# Cách 2: chuỗi bắt đầu bằng dấu thăng
a["A2"].value = "Cách 2"
a["A2"].hyperlink = "#" + dia_chi("Sheet B")
# Cách 3: công thức HYPERLINK
a["A3"].value = f'=HYPERLINK("#{dia_chi("Sheet B")}","Cách 3")'
wb.save("thu_3_cach.xlsx")

doc = load_workbook("thu_3_cach.xlsx")["Sheet A"]
print("Đọc lại file thử:")
for o in ("A1", "A2"):
    lk = doc[o].hyperlink
    print(f"  {o}: location={lk.location!r} target={lk.target!r}")
print(f"  A3: công thức {doc['A3'].value}")
