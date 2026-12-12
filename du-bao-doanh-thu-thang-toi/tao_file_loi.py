"""Tạo hai file lỗi hay gặp từ file doanh thu giả lập."""
import csv

import cau_hinh as ch

with open(ch.FILE_DU_LIEU, encoding="utf-8-sig") as f:
    dong = list(csv.reader(f))
tieu_de, du_lieu = dong[0], dong[1:]

# Lỗi 1: thiếu một tháng (quên dán dòng)
bo = "07/2025"
con_lai = [d for d in du_lieu if d[0] != bo]
with open("du_lieu/doanh_thu_thieu_thang.csv", "w", newline="",
          encoding="utf-8-sig") as f:
    csv.writer(f).writerows([tieu_de] + con_lai)
print(f"Lỗi 1: bỏ tháng {bo}, còn {len(con_lai)}/{len(du_lieu)} dòng")
print("  -> du_lieu/doanh_thu_thieu_thang.csv")

# Lỗi 2: doanh thu có dấu chấm ngăn cách hàng nghìn, thành chữ
cham = [[d[0], f"{int(d[1]):,}".replace(",", ".")] for d in du_lieu]
with open("du_lieu/doanh_thu_dau_cham.csv", "w", newline="",
          encoding="utf-8-sig") as f:
    csv.writer(f).writerows([tieu_de] + cham)
print(f"Lỗi 2: doanh thu dạng chữ, ví dụ '{cham[0][1]}'")
print("  -> du_lieu/doanh_thu_dau_cham.csv")
