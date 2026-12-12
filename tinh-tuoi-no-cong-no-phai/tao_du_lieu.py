"""Tạo file danh sách hóa đơn bán hàng GIẢ LẬP (số khởi tạo cố định 2026)."""
import os
import random
from datetime import datetime, timedelta

import pandas as pd

import quy_dinh as qd

rng = random.Random(2026)
CHOT = datetime.strptime(qd.NGAY_CHOT, qd.DINH_DANG_NGAY)

KHACH = [  # (tên giả định, số ngày được nợ)
    ("Công ty Minh Phát (Hải Phòng)", 30), ("Cửa hàng Hoa Mai (Huế)", 15),
    ("Công ty Đại Nam (Bình Dương)", 45), ("Siêu thị Tân Việt (Cần Thơ)", 30),
    ("Công ty An Khang (Đà Nẵng)", 30), ("Đại lý Bảo Long (Nghệ An)", 15),
    ("Công ty Sao Việt (TP.HCM)", 45), ("Nhà phân phối Hồng Hà (Hà Nội)", 30),
    ("Cửa hàng Thành Công (Đồng Nai)", 15), ("Công ty Phú Gia (Quảng Ninh)", 45),
    ("Đại lý Kim Ngân (Lâm Đồng)", 30), ("Công ty Thiên Ân (Khánh Hòa)", 30),
]


def hoa_don(tuoi, mau_no=None):
    ten, han = rng.choice(KHACH)
    ngay = CHOT - timedelta(days=tuoi)
    tien = rng.randrange(2_000_000, 120_000_000, 10_000)
    if tuoi > 120:
        p_thu_du = 0.85
    elif tuoi > 60:
        p_thu_du = 0.6
    else:
        p_thu_du = 0.25
    r = rng.random()
    if r < p_thu_du:
        thu = tien
    elif r < p_thu_du + 0.12:
        thu = round(tien * rng.uniform(0.3, 0.7), -4)
    else:
        thu = 0
    return {"ngay": ngay, "khach": ten, "han": han, "tien": tien, "thu": int(thu)}


# 1) 108 hóa đơn bình thường, rải từ 01/04 đến 30/09/2026
ds = [hoa_don(rng.randint(0, 182)) for _ in range(108)]

# 2) Lỗi cài sẵn (chỉ chọn trong các hóa đơn bình thường)
vi_tri = rng.sample(range(len(ds)), 5)
for i in vi_tri[:2]:                    # gõ nhầm ngày hóa đơn sang sau ngày chốt
    ds[i]["ngay"] = CHOT + timedelta(days=rng.randint(2, 6))
    ds[i]["thu"] = 0
for i in vi_tri[2:4]:                   # thu nhiều hơn số tiền hóa đơn
    ds[i]["thu"] = ds[i]["tien"] + 5_000_000
ds[vi_tri[4]]["han"] = -10              # hạn thanh toán trước ngày hóa đơn

# 3) 12 hóa đơn chưa thu, tuổi nợ nằm sát ranh giới các nhóm
for tuoi in (30, 31, 60, 61, 90, 91):
    for _ in range(2):
        h = hoa_don(tuoi)
        h["thu"] = 0
        ds.append(h)

ds.sort(key=lambda h: (h["ngay"], h["khach"]))
dong = []
for k, h in enumerate(ds):
    dong.append({
        "Số hóa đơn": f"HD{2600 + k:04d}", "Khách hàng": h["khach"],
        "Ngày hóa đơn": h["ngay"].strftime(qd.DINH_DANG_NGAY),
        "Hạn thanh toán": (h["ngay"] + timedelta(days=h["han"])).strftime(
            qd.DINH_DANG_NGAY),
        "Số tiền": h["tien"], "Đã thu": h["thu"]})

# 4) Hệ thống xuất lặp: 3 dòng bị ghi hai lần y hệt
nhan_doi = sorted(rng.sample(range(len(dong)), 3), reverse=True)
for i in nhan_doi:
    dong.insert(i + 1, dict(dong[i]))

os.makedirs("du_lieu", exist_ok=True)
duong_dan = "du_lieu/hoa_don_T09_2026.csv"
pd.DataFrame(dong).to_csv(duong_dan, index=False, encoding="utf-8-sig")

print(f"Đã tạo {duong_dan} (dữ liệu giả lập, seed 2026)")
print(f"  Ngày chốt sổ: {qd.NGAY_CHOT}")
print(f"  {len(dong)} dòng = {len(ds)} hóa đơn + 3 dòng xuất lặp")
print("Lỗi cài sẵn để thử script:")
print("  2 hóa đơn có ngày sau ngày chốt")
print("  2 hóa đơn thu nhiều hơn số tiền")
print("  1 hóa đơn có hạn thanh toán trước ngày hóa đơn")
print("  12 hóa đơn chưa thu, tuổi nợ 30, 31, 60, 61, 90, 91 (mỗi mức 2)")
