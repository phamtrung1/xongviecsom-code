"""Giả lập tình huống: ba người cùng xin nghỉ một ngày thứ Bảy."""
import csv

from quy_dinh import FILE_NGHI

with open(FILE_NGHI, encoding="utf-8") as f:
    dong = list(csv.reader(f))
them = [[m, "16/01/2027", "Dự đám cưới đồng nghiệp"]
        for m in ["NV02", "NV04", "NV07"]]
co_san = {(r[0], r[1]) for r in dong}
them = [r for r in them if (r[0], r[1]) not in co_san]
ra = "du_lieu/dang_ky_nghi_them.csv"
with open(ra, "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows(dong + them)
print(f"Đã tạo {ra}: thêm {len(them)} đơn nghỉ thứ Bảy 16/01/2027")
for r in them:
    print(f"  {r[0]}  {r[1]}  {r[2]}")
