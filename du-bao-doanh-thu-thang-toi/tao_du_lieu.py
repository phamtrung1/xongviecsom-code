"""Tạo doanh thu tháng GIẢ LẬP (seed cố định) cho một cửa hàng giả định."""
import csv
import os
import random

import cau_hinh as ch
from tien_ich import trieu

# Hệ số mùa vụ theo tháng dương lịch: Tết thấp, cuối năm cao
HE_SO_MUA = [0.93, 0.86, 0.98, 0.99, 1.00, 0.97,
             0.96, 0.98, 1.01, 1.05, 1.14, 1.24]
TANG_TRUONG = 1.011                  # nền tăng 1,1% mỗi tháng
SO_THANG = 47                        # 01/2023 đến 11/2026

rng = random.Random(2026)
dong = []
nam, thang = 2023, 1
for i in range(SO_THANG):
    gia_tri = 640_000_000 * TANG_TRUONG ** i * HE_SO_MUA[thang - 1]
    gia_tri *= rng.gauss(1, 0.03)
    if (nam, thang) == (2025, 6):
        gia_tri *= 1.45              # đợt xả kho một lần
    dong.append((f"{thang:02d}/{nam}", int(round(gia_tri, -5))))
    thang += 1
    if thang == 13:
        nam, thang = nam + 1, 1

os.makedirs("du_lieu", exist_ok=True)
with open(ch.FILE_DU_LIEU, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow([ch.COT_THANG, ch.COT_TIEN])
    w.writerows(dong)

thap = min(dong, key=lambda d: d[1])
cao = max(dong, key=lambda d: d[1])
tong_2025 = sum(v for t, v in dong if t.endswith("/2025"))
print(f"Đã tạo {ch.FILE_DU_LIEU} (số khởi tạo 2026, dữ liệu giả lập)")
print(f"  {len(dong)} tháng, từ {dong[0][0]} đến {dong[-1][0]}")
print(f"  Thấp nhất: {thap[0]}, {trieu(thap[1])} triệu đồng")
print(f"  Cao nhất : {cao[0]}, {trieu(cao[1])} triệu đồng")
print(f"  Tổng năm 2025: {trieu(tong_2025)} triệu đồng")
print("Cài sẵn: nền tăng 1,1% mỗi tháng, mùa vụ (Tết thấp, cuối năm cao),")
print("  và tháng 06/2025 có đợt xả kho, cao hơn bình thường 45%.")
