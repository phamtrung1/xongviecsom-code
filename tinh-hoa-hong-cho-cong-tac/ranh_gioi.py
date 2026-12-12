"""So sánh hai cách hiểu "bậc thang" quanh các mốc doanh số.
Từng phần: mỗi đoạn một tỷ lệ. Toàn phần: cả doanh số theo tỷ lệ của bậc đạt."""
import csv

import quy_dinh as qd
from tinh_hoa_hong import so

MAU = [19_900_000, 20_000_000, 20_100_000, 49_900_000, 50_100_000,
       99_900_000, 100_100_000]


def tung_phan(ds):
    tong = 0
    for tu, den, t in qd.BAC_THANG:
        phan = max(0, (ds if den is None else min(ds, den)) - tu)
        tong += phan * t
    return tong // 100


def toan_phan(ds):
    t = [t for tu, _, t in qd.BAC_THANG if ds > tu][-1]
    return ds * t // 100


print(f"{'Doanh số':>12} {'Từng phần':>12} {'Toàn phần':>12}")
dong = []
for ds in MAU:
    a, b = tung_phan(ds), toan_phan(ds)
    print(f"{so(ds):>12} {so(a):>12} {so(b):>12}")
    dong.append([so(ds), so(a), so(b)])
with open("so_sanh_cach_tinh.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Doanh số (đồng)", "Từng phần", "Toàn phần"])
    w.writerows(dong)

# Tăng 200.000 đồng doanh số quanh mốc 20 triệu thì hoa hồng tăng bao nhiêu?
for ten, h in [("từng phần", tung_phan), ("toàn phần", toan_phan)]:
    tang = h(20_100_000) - h(19_900_000)
    print(f"Doanh số tăng 200.000 đồng quanh mốc 20 triệu, {ten}: "
          f"+{so(tang)} đồng")
