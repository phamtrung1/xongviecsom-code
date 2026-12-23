"""Giả lập sự cố hay gặp: sổ quỹ được xuất từ phần mềm hoặc gõ tay với số tiền
có dấu chấm ngăn cách hàng nghìn (1250000 -> 1.250.000), nên cột tiền thành
chữ chứ không còn là số."""
import csv

with open("du_lieu/so_quy_T11_2026.csv", encoding="utf-8") as f:
    dong = list(csv.reader(f))
doi = 0
for d in dong[1:]:
    if d[3] and doi < 5:                         # 5 phiếu thu đầu tiên
        d[3] = f"{int(d[3]):,}".replace(",", ".")
        doi += 1
with open("du_lieu/so_quy_T11_go_tay.csv", "w", newline="",
          encoding="utf-8") as f:
    csv.writer(f).writerows(dong)
print(f"Đã tạo du_lieu/so_quy_T11_go_tay.csv ({len(dong) - 1} dòng)")
print("Đổi số tiền 5 phiếu thu đầu sang dạng có dấu chấm. Dòng đầu bị đổi:")
print(" ", ", ".join(next(d for d in dong[1:] if "." in d[3])))
