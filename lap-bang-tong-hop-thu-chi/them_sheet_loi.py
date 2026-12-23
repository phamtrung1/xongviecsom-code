"""Giả lập tháng 7: thủ quỹ gửi sheet mới gộp thu và chi vào một cột "Số tiền"."""
from openpyxl import load_workbook

wb = load_workbook("so_quy_2026.xlsx")
ws = wb.create_sheet("T07", index=6)
ws.append(["SỔ QUỸ TIỀN MẶT"])
ws.append(["Tháng 07/2026"])
ws.append([])
ws.append(["Ngày", "Số phiếu", "Diễn giải", "Số tiền", "Loại", "Tồn"])
ws.append([None, None, "Số dư đầu kỳ", None, None, 97_650_000])
ws.append(["03/07/2026", "PT201", "Thu tiền bán hàng lẻ", 4_500_000, "Thu", 102_150_000])
ws.append(["04/07/2026", "PC301", "Chi ship hàng cho khách", 250_000, "Chi", 101_900_000])
wb.save("so_quy_2026.xlsx")
print("Đã thêm sheet T07 vào so_quy_2026.xlsx (cột Số tiền và Loại).")
