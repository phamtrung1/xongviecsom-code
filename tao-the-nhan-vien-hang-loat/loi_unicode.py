"""Hai chữ trông giống hệt nhau nhưng máy thấy khác nhau: dựng sẵn và tổ hợp."""
import unicodedata

from openpyxl import load_workbook

from chuan_hoa import chuan_hoa_ten

ws = load_workbook("danh_sach_nhan_vien.xlsx")["Nhân viên"]
ten = next(r[2] for r in ws.iter_rows(min_row=2, values_only=True)
           if r[1] == "NV0016")
nfc = unicodedata.normalize("NFC", ten)
print(f"Ô Họ tên của NV0016: '{ten}'")
print(f"  Số ký tự: {len(ten)} (tổ hợp) so với {len(nfc)} (dựng sẵn)")
print(f"  Bằng nhau khi so sánh? {ten == nfc}")
print(f"  Viết hoa bằng .title() ngay:   '{ten.title()}'")
print(f"  Dựng sẵn (NFC) rồi mới viết hoa: '{chuan_hoa_ten(ten)}'")
