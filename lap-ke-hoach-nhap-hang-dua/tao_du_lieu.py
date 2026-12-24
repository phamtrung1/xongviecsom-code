"""Tạo dữ liệu mẫu (tổng hợp, seed cố định) cho một shop đồ bếp giả định.

Tạo 3 file: don_hang.csv, san_pham.csv, het_hang.csv.
"""
import csv
from datetime import timedelta

import numpy as np

import quy_dinh as q

rng = np.random.default_rng(86)

# mã, tên, bán TB/ngày, ngày giao, lô nhập, giá vốn, tồn (ngày bán), đang về
SAN_PHAM = [
    ("SP-01", "Hộp cơm giữ nhiệt", 6.0, 7, 24, 68000, 11, 0),
    ("SP-02", "Bình giữ nhiệt 500ml", 4.5, 14, 36, 95000, 8, 72),
    ("SP-03", "Bộ dao thớt mini", 3.0, 5, 12, 52000, 60, 0),
    ("SP-04", "Chảo chống dính 24cm", 5.0, 10, 20, 120000, 13, 0),
    ("SP-05", "Túi zip đựng thực phẩm", 9.0, 3, 100, 18000, 9, 0),
    ("SP-06", "Khay nhựa chia ngăn", 2.5, 18, 50, 31000, 20, 0),
    ("SP-07", "Cốc thủy tinh 350ml", 7.0, 6, 48, 24000, 50, 0),
    ("SP-08", "Giá treo đồ nhà bếp", 1.8, 21, 30, 76000, 120, 0),
    ("SP-09", "Đũa gỗ bộ 10 đôi", 8.0, 4, 60, 22000, 45, 0),
    ("SP-10", "Máy xay mini", 1.2, 12, 10, 215000, 21, 0),
    ("SP-11", "Khăn lau đa năng", 10.0, 5, 100, 9000, 35, 0),
    ("SP-12", "Kẹp túi thực phẩm", 0.6, 8, 50, 6000, 30, 0),
]
SP_HET_HANG = "SP-04"                       # sản phẩm có ngày hết hàng
NGAY_HET_HANG = [q.NGAY_CHOT - timedelta(days=k) for k in range(12, 3, -1)]
SO_NGAY_LICH_SU = 120

ngay_dau = q.NGAY_CHOT - timedelta(days=SO_NGAY_LICH_SU - 1)
dong_don, so_dong_ma_lech, so_dong_huy = [], 0, 0
stt = 100000
for i in range(SO_NGAY_LICH_SU):
    ngay = ngay_dau + timedelta(days=i)
    dong_ngay = []
    for ma, ten, toc_do, _, _, _, _, _ in SAN_PHAM:
        he_so = 1.25 if ngay.weekday() >= 5 else 1.0
        if ma == "SP-02":                   # bình giữ nhiệt đang bán tăng dần
            he_so *= 0.8 + 0.4 * i / SO_NGAY_LICH_SU
        if ngay in q.NGAY_LOAI_TRU:         # ngày khuyến mãi 12/12
            he_so *= 2.6
        n = int(rng.poisson(toc_do * he_so))
        if ma == SP_HET_HANG and ngay in NGAY_HET_HANG:
            n = 0                           # hết hàng thì không có đơn
        while n > 0:
            sl = min(n, int(rng.choice([1, 2, 3], p=[0.7, 0.25, 0.05])))
            n -= sl
            stt += 1
            ma_ghi = ma
            kieu = rng.random()
            if kieu < 0.03:
                ma_ghi = ma.lower()
            elif kieu < 0.06:
                ma_ghi = ma + " "
            elif kieu < 0.08:
                ma_ghi = " " + ma
            so_dong_ma_lech += ma_ghi != ma
            trang_thai = "Đã hủy" if rng.random() < 0.04 else "Hoàn thành"
            so_dong_huy += trang_thai == "Đã hủy"
            dong_ngay.append([ngay.strftime("%d/%m/%Y"), f"DH{stt}",
                              ma_ghi, sl, trang_thai])
    for k in rng.permutation(len(dong_ngay)):
        dong_don.append(dong_ngay[k])

with open("don_hang.csv", "w", newline="", encoding="utf-8") as f:
    ghi = csv.writer(f)
    ghi.writerow(["Ngày", "Mã đơn", "Mã SP", "SL", "Trạng thái"])
    ghi.writerows(dong_don)

with open("san_pham.csv", "w", newline="", encoding="utf-8") as f:
    ghi = csv.writer(f)
    ghi.writerow(["Mã SP", "Tên sản phẩm", "Tồn kho", "Đang về",
                  "Giao hàng (ngày)", "Lô nhập", "Giá vốn"])
    for ma, ten, toc_do, giao, lo, gia, ngay_ton, dang_ve in SAN_PHAM:
        ghi.writerow([ma, ten, round(toc_do * ngay_ton), dang_ve,
                      giao, lo, gia])

with open("het_hang.csv", "w", newline="", encoding="utf-8") as f:
    ghi = csv.writer(f)
    ghi.writerow(["Mã SP", "Ngày"])
    for ngay in NGAY_HET_HANG:
        ghi.writerow([SP_HET_HANG, ngay.strftime("%d/%m/%Y")])

print(f"don_hang.csv: {len(dong_don)} dòng, "
      f"{ngay_dau:%d/%m/%Y} đến {q.NGAY_CHOT:%d/%m/%Y}")
print(f"  {len(SAN_PHAM)} sản phẩm, {so_dong_huy} dòng đã hủy, "
      f"{so_dong_ma_lech} dòng mã gõ lệch")
print(f"san_pham.csv: {len(SAN_PHAM)} sản phẩm (tồn, đang về, ngày giao, lô)")
print(f"het_hang.csv: {SP_HET_HANG} hết hàng {len(NGAY_HET_HANG)} ngày "
      f"({NGAY_HET_HANG[0]:%d/%m} đến {NGAY_HET_HANG[-1]:%d/%m})")
