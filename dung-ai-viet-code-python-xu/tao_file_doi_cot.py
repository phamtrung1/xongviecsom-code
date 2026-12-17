"""Giả lập tháng sau: người lập bảng đổi tên cột "Thành tiền" thành
"Doanh thu". Code viết theo đề cũ phải dừng lại, không được tính bừa."""
from openpyxl import load_workbook

wb = load_workbook("doanh_so_T11_2026.xlsx")
ws = wb["T11_2026"]
for c in ws[4]:
    if c.value == "Thành tiền":
        c.value = "Doanh thu"
wb.save("doanh_so_doi_cot.xlsx")
print("Đã tạo doanh_so_doi_cot.xlsx: cột 'Thành tiền' đổi tên 'Doanh thu'")
print("Tiêu đề dòng 4:", [c.value for c in ws[4]][7:])
