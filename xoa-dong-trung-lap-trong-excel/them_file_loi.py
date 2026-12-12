"""Giả lập một file danh bạ do đồng nghiệp gửi, thiếu cột SĐT."""
from openpyxl import Workbook

wb = Workbook()
ws = wb.active
ws.append(["Mã KH", "Họ tên", "Số điện thoại", "Email", "Tỉnh/Thành"])
ws.append(["KH9001", "Trần Văn Bảo", "0911222333", "bao.tv1@gmail.com",
           "Đà Nẵng"])
ws.append(["KH9002", "Lê Thị Cúc", "0922333444", None, "Cần Thơ"])
wb.save("danh_ba_thieu_cot.xlsx")

print("Đã tạo danh_ba_thieu_cot.xlsx với các cột:")
print("  " + " | ".join(o.value for o in ws[1]))
