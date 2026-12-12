"""Giả lập sự cố hay gặp: cột Số tiền được định dạng có dấu chấm phân cách
hàng nghìn rồi lưu thành chữ (12500000 -> 12.500.000)."""
import csv

with open("du_lieu/hoa_don_T09_2026.csv", encoding="utf-8-sig") as f:
    dong = list(csv.reader(f))
for d in dong[1:]:
    for i in (4, 5):
        d[i] = f"{int(d[i]):,}".replace(",", ".")
with open("du_lieu/hoa_don_T09_dau_cham.csv", "w", newline="",
          encoding="utf-8-sig") as f:
    csv.writer(f).writerows(dong)
print(f"Đã tạo du_lieu/hoa_don_T09_dau_cham.csv ({len(dong) - 1} dòng)")
print(f"Dòng đầu: {dong[1][0]}, {dong[1][2]}, Số tiền '{dong[1][4]}'")
