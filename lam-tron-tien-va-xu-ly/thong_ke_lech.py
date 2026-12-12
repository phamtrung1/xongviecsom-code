"""Thử 2.000 lô chia tiền ngẫu nhiên (seed cố định): làm tròn từng dòng
lệch bao nhiêu lần, còn cách phát phần dư thì sao."""
import json
import random
from collections import Counter
from fractions import Fraction

from phan_bo import chia_chinh_xac, lam_tron

rd = random.Random(2111)
SO_LO = 2000
lech_thuong = Counter()
lech_dong_max = Fraction(0)
khop = True
for _ in range(SO_LO):
    n = rd.randint(6, 20)
    tong = rd.randint(10_000_000, 200_000_000)
    w = [rd.randint(20, 400) for _ in range(n)]
    chinh_xac = [Fraction(tong * x, sum(w)) for x in w]
    lech_thuong[sum(lam_tron(c) for c in chinh_xac) - tong] += 1
    tien = chia_chinh_xac(tong, w)
    khop = khop and sum(tien) == tong
    lech_dong_max = max([lech_dong_max]
                        + [abs(t - c) for t, c in zip(tien, chinh_xac)])

sai = SO_LO - lech_thuong[0]
print(f"Số lô thử: {SO_LO}, mỗi lô 6 đến 20 dòng")
print("Làm tròn từng dòng rồi cộng lại:")
print(f"  Lô tổng bị lệch : {sai}/{SO_LO} ({sai / SO_LO:.1%})")
print(f"  Lệch lớn nhất   : {max(abs(k) for k in lech_thuong)} đồng")
print("Phát phần dư cho dòng có phần lẻ lớn nhất:")
print(f"  Mọi lô khớp tổng: {'có' if khop else 'KHÔNG'}")
toi_da = f"{float(lech_dong_max):.4f}".replace(".", ",")
print(f"  Mỗi dòng lệch so với số chính xác tối đa {toi_da} đồng")
print("Phân bố độ lệch khi làm tròn từng dòng (số lô):")
for k, v in sorted(lech_thuong.items()):
    print(f"  {'khớp' if k == 0 else f'{k:+d} đồng':<9}: {v}")
json.dump([{"label": "khớp" if k == 0 else f"{k:+d} đồng", "value": v}
           for k, v in sorted(lech_thuong.items())],
          open("lech_thuong.json", "w", encoding="utf-8"), ensure_ascii=False)
