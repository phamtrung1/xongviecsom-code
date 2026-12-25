"""Giả lập lỗi hay gặp: shop bán thêm sản phẩm mới nhưng quên khai giá vốn.

Xuất lại file tháng 12, trong đó có 2 đơn của SKU mới GOI1 (gối tựa lưng).
Bảng giá vốn vẫn để nguyên như cũ.
"""
from openpyxl import load_workbook

FILE = "du_lieu/don_hang_2026_12.xlsx"
wb = load_workbook(FILE)
ws = wb.active
moi = [
    ["261224X0901", "24/12/2026 09:12", "Đã hoàn thành", "khach_0412",
     "Hà Nội", "GOI1", "Gối tựa lưng", 1, "₫159.000", "₫0", "₫14.000",
     "₫159.000"],
    ["261224X0902", "24/12/2026 15:40", "Đã hoàn thành", "khach_7730",
     "Đà Nẵng", "GOI1", "Gối tựa lưng", 2, "₫159.000", "₫10.000",
     "₫14.000", "₫308.000"],
]
for dong in moi:
    ws.append(dong)
wb.save(FILE)
print(f"Đã thêm {len(moi)} đơn SKU GOI1 vào {FILE}")
print("Bảng giá vốn du_lieu/gia_von.csv: giữ nguyên, chưa có GOI1")
