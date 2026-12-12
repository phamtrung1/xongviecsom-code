"""Giả lập lỗi hay gặp: có người dán thêm một dòng cho mã đã có trong danh mục,
cùng ngày áp dụng nhưng khác giá. Ghi ra file riêng, không đụng file gốc."""
from datetime import date

from openpyxl import load_workbook

wb = load_workbook("du_lieu/danh_muc_hang_hoa.xlsx")
ws = wb.active
goc = next(r for r in ws.iter_rows(min_row=2, values_only=True)
           if r[0] == "02004")
ws.append(["02004", goc[1], goc[2], goc[3], goc[4] + 5_000, date(2026, 1, 1)])
ws.cell(ws.max_row, 6).number_format = "DD/MM/YYYY"
wb.save("du_lieu/danh_muc_loi.xlsx")
print("Đã tạo du_lieu/danh_muc_loi.xlsx: thêm 1 dòng cho mã 02004")
print(f"  dòng cũ: {goc[4]:,} đồng · dòng mới: {goc[4] + 5_000:,} đồng"
      .replace(",", "."))
print("  cả hai đều ghi ngày áp dụng 01/01/2026")
