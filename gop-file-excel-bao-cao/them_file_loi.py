"""Giả lập tháng 7: Cần Thơ gửi file có cột Đơn giá nhưng thiếu Doanh thu."""
from datetime import datetime

from openpyxl import Workbook

wb = Workbook()
ws = wb.active
ws.append(["Ngày", "Mã đơn", "Chi nhánh", "Sản phẩm", "Số lượng", "Đơn giá"])
ws.append([datetime(2026, 7, 1), "CT-2607-001", "Cần Thơ", "Giấy A4", 5,
           385000])
ws.append([datetime(2026, 7, 2), "CT-2607-002", "Cần Thơ", "Bút bi", 20,
           60000])
wb.save("du_lieu/CT_doanhthu_T7.xlsx")

print("Đã thêm du_lieu/CT_doanhthu_T7.xlsx với các cột:")
print("  " + " | ".join(o.value for o in ws[1]))
