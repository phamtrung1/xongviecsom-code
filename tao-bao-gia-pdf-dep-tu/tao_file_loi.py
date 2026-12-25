"""Giả lập lỗi hay gặp: ai đó đổi tên cột giá trong bảng giá rồi lưu lại."""
from openpyxl import load_workbook

wb = load_workbook("bang_gia.xlsx")
ws = wb.worksheets[0]
ws["D1"] = "Giá lẻ (đ)"                  # trước đây là "Giá bán lẻ"
wb.save("bang_gia_doi_ten_cot.xlsx")
print("Đã tạo bang_gia_doi_ten_cot.xlsx: cột 'Giá bán lẻ' -> 'Giá lẻ (đ)'")
