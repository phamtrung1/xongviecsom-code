"""Giả lập lỗi hay gặp: ai đó nhân bản sheet tháng 3 để thử, rồi quên xóa."""
from openpyxl import load_workbook

wb = load_workbook("du_lieu/chi_phi_2026.xlsx")
ban_sao = wb.copy_worksheet(wb["T3-2026"])
ban_sao.title = "T3-2026 (2)"        # tên Excel tự đặt khi nhân bản sheet
wb.move_sheet(ban_sao, offset=-(len(wb.sheetnames) - 1 - 6))
wb.save("du_lieu/chi_phi_2026_v2.xlsx")
print("Đã tạo du_lieu/chi_phi_2026_v2.xlsx: thêm sheet 'T3-2026 (2)'")
print("  " + " | ".join(repr(t) for t in wb.sheetnames[4:9]))
