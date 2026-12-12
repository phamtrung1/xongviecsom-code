"""Bốn cái bẫy hay gặp khi xử lý ngày tháng trong Python."""
from datetime import datetime

from lich_nghi import doc_ngay

# Bẫy 1: sắp xếp ngày khi ngày còn là chuỗi chữ
cac_ngay = ["09/06/2027", "28/04/2027", "10/05/2027"]
print("1) Sắp xếp dạng chữ :", sorted(cac_ngay))
print("   Sắp xếp dạng ngày :", sorted(cac_ngay, key=doc_ngay))

# Bẫy 2 và 3: ngày không có thật, sai định dạng -> Python báo lỗi ngay
for so, chuoi in enumerate(["31/04/2027", "2027-05-12"], start=2):
    try:
        doc_ngay(chuoi)
    except ValueError as loi:
        print(f"{so}) Đọc '{chuoi}' -> ValueError:\n   {loi}")

# Bẫy 4: cùng một chuỗi, hai cách hiểu. Python không tự biết đúng sai.
chuoi = "05/04/2027"
kieu_vn = datetime.strptime(chuoi, "%d/%m/%Y").date()
kieu_my = datetime.strptime(chuoi, "%m/%d/%Y").date()
print(f"4) '{chuoi}' kiểu ngày/tháng: {kieu_vn.day} tháng {kieu_vn.month}"
      f" | kiểu tháng/ngày: {kieu_my.day} tháng {kieu_my.month}")
print("   Chênh nhau", abs((kieu_vn - kieu_my).days), "ngày, cả hai đều hợp lệ")
