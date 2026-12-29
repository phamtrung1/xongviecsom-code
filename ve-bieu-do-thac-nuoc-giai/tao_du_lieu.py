"""Tạo dữ liệu đơn hàng giả lập của 2 tháng (10 và 11/2026), seed cố định.

Cài sẵn những nguyên nhân khiến doanh thu thay đổi: khách mới, khách ngừng
mua, một nhóm hàng giảm giá, và các dòng hàng trả lại (số âm).
"""
import random

import pandas as pd

random.seed(2026)

CHI_NHANH = ["Hà Nội", "TP Hồ Chí Minh", "Đà Nẵng"]
NHOM = {  # nhóm hàng: (giá thấp nhất, giá cao nhất) của một dòng, triệu đồng
    "Nồi chiên không dầu": (4, 18),
    "Máy lọc nước": (8, 35),
    "Quạt điều hòa": (5, 22),
    "Phụ kiện": (1, 6),
}
KHACH = [f"KH{i:03d}" for i in range(1, 41)]
CN_KHACH = {k: random.choice(CHI_NHANH) for k in KHACH}
KHACH_MOI = ["KH037", "KH038", "KH039"]      # chỉ mua từ tháng 11
KHACH_NGUNG = ["KH004", "KH019"]             # chỉ mua ở tháng 10

dong = []
ma = 1000


def them_don(thang, khach, nhom, so_dong, he_so=1.0):
    global ma
    for _ in range(so_dong):
        ma += 1
        lo, hi = NHOM[nhom]
        tien = round(random.uniform(lo, hi) * he_so, 1) * 1_000_000
        tien = round(tien)
        ngay = random.randint(1, 28)
        dong.append([f"{ngay:02d}/{thang:02d}/2026", f"DH{ma}", khach,
                     CN_KHACH[khach], nhom, int(tien)])


for thang in (10, 11):
    for k in KHACH:
        if thang == 10 and k in KHACH_MOI:
            continue
        if thang == 11 and k in KHACH_NGUNG:
            continue
        so_nhom = random.choice([1, 2, 2, 3])
        for nhom in random.sample(list(NHOM), so_nhom):
            he_so = 1.0
            if thang == 11 and nhom == "Quạt điều hòa":
                he_so = 0.72                       # tháng 11 hết mùa nóng
            if thang == 11 and nhom == "Máy lọc nước":
                he_so = 1.25                       # chạy khuyến mãi cuối năm
            if k in KHACH_MOI:
                he_so *= 2.2                       # khách mới mua lô lớn
            them_don(thang, k, nhom, random.choice([1, 2, 3]), he_so)

# Hàng trả lại: dòng doanh thu âm
for thang, so in ((10, 3), (11, 6)):
    for _ in range(so):
        k = random.choice([x for x in KHACH if x not in KHACH_MOI + KHACH_NGUNG])
        nhom = random.choice(list(NHOM))
        ma += 1
        tien = -round(random.uniform(*NHOM[nhom]) * 0.8, 1) * 1_000_000
        dong.append([f"{random.randint(1, 28):02d}/{thang:02d}/2026",
                     f"TL{ma}", k, CN_KHACH[k], nhom, round(tien)])

bang = pd.DataFrame(dong, columns=["Ngày", "Mã đơn", "Khách hàng",
                                   "Chi nhánh", "Nhóm hàng", "Doanh thu"])
bang = bang.sample(frac=1, random_state=7).reset_index(drop=True)
bang.to_csv("don_hang.csv", index=False, encoding="utf-8")

thang = pd.to_datetime(bang["Ngày"], format="%d/%m/%Y").dt.month
print(f"Đã tạo don_hang.csv: {len(bang)} dòng, {bang['Khách hàng'].nunique()}"
      " khách hàng")
for m in (10, 11):
    sub = bang[thang == m]
    tien = f"{sub['Doanh thu'].sum():,}".replace(",", ".")
    print(f"  Tháng {m}: {len(sub)} dòng, doanh thu {tien} đ")
print(f"Dòng hàng trả lại (âm): {(bang['Doanh thu'] < 0).sum()}")
print(f"Khách mới tháng 11: {len(KHACH_MOI)} | khách ngừng mua: "
      f"{len(KHACH_NGUNG)}")
