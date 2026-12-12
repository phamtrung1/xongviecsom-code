"""Tạo file xuất đơn hàng GIẢ LẬP của một shop online giả định.

Dữ liệu tổng hợp, seed cố định 41, từ 01/01/2025 đến 30/11/2026. Cố tình
cài sẵn: cuối tuần bán nhiều hơn, ngày khuyến mãi 11/11 và 12/12, nghỉ Tết,
đơn huỷ và hoàn hàng, và các dòng bị xuất trùng.
"""
import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

rd = random.Random(41)
DAU, CUOI = date(2025, 1, 1), date(2026, 11, 30)
NGHI_TET = [(date(2025, 1, 27), date(2025, 2, 2)),
            (date(2026, 2, 15), date(2026, 2, 21))]
KHUYEN_MAI = {(11, 11): 2.2, (12, 12): 1.8}
GIA = [89_000, 129_000, 159_000, 199_000, 249_000, 349_000, 490_000]
TRONG_SO = [20, 22, 20, 15, 11, 8, 4]
HE_SO_THU = [0.9, 0.9, 0.95, 1.0, 1.05, 1.25, 1.35]    # thứ Hai .. Chủ nhật

dong = []
d, so = DAU, 0
while d <= CUOI:
    if any(a <= d <= b for a, b in NGHI_TET):
        d += timedelta(days=1)
        continue
    tang = 1 + 0.25 * (d - DAU).days / 700               # tăng dần theo thời gian
    tb = 42 * tang * HE_SO_THU[d.weekday()] * KHUYEN_MAI.get((d.month, d.day), 1)
    for _ in range(max(0, round(rd.gauss(tb, tb * 0.12)))):
        so += 1
        luc = datetime(d.year, d.month, d.day, rd.choice(
            [8, 9, 10, 11, 12, 13, 14, 15, 16, 19, 20, 21, 22]),
            rd.randint(0, 59))
        tien = sum(rd.choices(GIA, TRONG_SO)[0] for _ in range(rd.choice([1, 1, 1, 2])))
        gan_cuoi = (CUOI - d).days < 3
        tt = rd.choices(["Hoàn thành", "Đã huỷ", "Hoàn hàng"], [88, 7, 5])[0]
        if gan_cuoi and tt == "Hoàn thành":
            tt = "Đang giao"
        dong.append([f"DH{so:06d}", luc.strftime("%d/%m/%Y %H:%M"), tt, tien])
    d += timedelta(days=1)

n_that = len(dong)
trung = rd.sample(range(n_that), 360)                    # xuất chồng hai lần
dong += [dong[i] for i in trung]
rd.shuffle(dong)

Path("du_lieu").mkdir(exist_ok=True)
with open("du_lieu/don_hang.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["Mã đơn", "Ngày đặt", "Trạng thái", "Tiền hàng"])
    w.writerows(dong)


def so_vn(x):
    return f"{x:,}".replace(",", ".")


print("Đã tạo du_lieu/don_hang.csv (dữ liệu giả lập, seed 41)")
print(f"Từ {DAU:%d/%m/%Y} đến {CUOI:%d/%m/%Y}: {so_vn(n_that)} đơn thật")
print(f"Cài sẵn {len(trung)} dòng xuất trùng, tổng {so_vn(len(dong))} dòng")
for t in ["Hoàn thành", "Đang giao", "Đã huỷ", "Hoàn hàng"]:
    print(f"  {t:<12}{so_vn(sum(1 for r in dong[:] if r[2] == t)):>8} dòng")
print("Nghỉ Tết: 27/01-02/02/2025 và 15/02-21/02/2026 (không có đơn)")
