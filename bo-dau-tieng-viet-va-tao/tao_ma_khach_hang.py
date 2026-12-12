"""Gán mã khách hàng không trùng cho một file danh sách khách.

Cách dùng: python tao_ma_khach_hang.py du_lieu/khach_hang_T01.xlsx
Sổ mã so_ma_khach_hang.csv được giữ lại giữa các lần chạy.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

from lam_sach import chu_cai_dau, chuan_sdt, khoa_khach, ten_gon

SO_MA = Path("so_ma_khach_hang.csv")
COT = ["Họ tên", "Số điện thoại"]


def doc_so_ma():
    if not SO_MA.exists():
        return []
    with open(SO_MA, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


duong = Path(sys.argv[1])
bang = pd.read_excel(duong, dtype=object)
thieu = [c for c in COT if c not in bang.columns]
if thieu:
    sys.exit(f"Lỗi: {duong.name} thiếu cột {', '.join(thieu)}")

# 1) Kiểm tra từng dòng; có lỗi thì dừng, không ghi gì
loi = []
for i, r in bang.iterrows():
    if len(ten_gon(r["Họ tên"]).split()) < 2:
        loi.append((i + 2, "họ tên cần ít nhất 2 từ", r["Họ tên"]))
    elif not chuan_sdt(r["Số điện thoại"]):
        loi.append((i + 2, "số điện thoại không hợp lệ", r["Số điện thoại"]))
if loi:
    print(f"Dừng: {duong.name} có {len(loi)} dòng lỗi, chưa gán mã nào.")
    for dong, ly_do, gia_tri in loi[:8]:
        print(f"  dòng {dong}: {ly_do} (đang là {gia_tri!r})")
    print(f"Sổ mã giữ nguyên {len(doc_so_ma())} khách. Sửa file rồi chạy lại.")
    sys.exit(1)

# 2) Nạp sổ mã cũ: khóa -> mã, và số thứ tự lớn nhất của từng tiền tố
so = doc_so_ma()
ma_cua = {r["khoa"]: r["ma"] for r in so}
lon_nhat = {}
for r in so:
    _, tien_to, stt = r["ma"].split("-")
    lon_nhat[tien_to] = max(lon_nhat.get(tien_to, 0), int(stt))
so_cu = len(so)

# 3) Gán mã: khách đã có thì dùng lại mã cũ, khách mới thì lấy số kế tiếp
ma_dong, thay_trong_file, gap_lai = [], 0, 0
da_gap_trong_file = set()
for _, r in bang.iterrows():
    khoa = khoa_khach(r["Họ tên"], chuan_sdt(r["Số điện thoại"]))
    if khoa in ma_cua:
        if khoa in da_gap_trong_file:
            thay_trong_file += 1
        else:
            gap_lai += 1
            da_gap_trong_file.add(khoa)
    else:
        tien_to = chu_cai_dau(r["Họ tên"])
        lon_nhat[tien_to] = lon_nhat.get(tien_to, 0) + 1
        ma_cua[khoa] = f"KH-{tien_to}-{lon_nhat[tien_to]:03d}"
        so.append({"ma": ma_cua[khoa], "khoa": khoa,
                   "ten": ten_gon(r["Họ tên"]).title(),
                   "sdt": chuan_sdt(r["Số điện thoại"]),
                   "nguon": duong.name})
        da_gap_trong_file.add(khoa)
    ma_dong.append(ma_cua[khoa])

# 4) Kiểm tra không trùng rồi mới ghi
cac_ma = [r["ma"] for r in so]
assert len(cac_ma) == len(set(cac_ma)), "có mã trùng!"
assert len({r["khoa"] for r in so}) == len(so), "một khách có hai mã!"
so.sort(key=lambda r: r["ma"])
with open(SO_MA, "w", newline="", encoding="utf-8") as f:
    ghi = csv.DictWriter(f, fieldnames=["ma", "khoa", "ten", "sdt", "nguon"])
    ghi.writeheader()
    ghi.writerows(so)

bang.insert(0, "Mã khách hàng", ma_dong)
bang.insert(2, "Tên không dấu", [ten_gon(t).title() for t in bang["Họ tên"]])
bang.insert(4, "SĐT chuẩn", [chuan_sdt(o) for o in bang["Số điện thoại"]])
bang.to_excel(f"ma_{duong.name}", index=False)

# 5) Báo cáo ngắn
so_moi = len(so) - so_cu
print(f"Đọc {duong.name}: {len(bang)} dòng")
print(f"  Khách mới nhận mã: {so_moi}")
print(f"  Khách đã có mã từ trước (dùng lại): {gap_lai}")
print(f"  Dòng nhập lặp trong file: {thay_trong_file}")
print(f"Sổ mã: {len(so)} khách, {len(set(cac_ma))} mã khác nhau, không trùng")

ten_ma = {}
for r in so:
    ten_ma.setdefault(r["ten"], []).append(r["ma"])
cung_ten = {t: m for t, m in ten_ma.items() if len(m) > 1}
print(f"Họ tên có từ 2 mã trở lên (cần xem tay): {len(cung_ten)}")
for t, m in list(cung_ten.items())[:3]:
    print(f"  {t}: {', '.join(m)}")
tp = Counter(r["ma"].split("-")[1] for r in so).most_common(1)[0]
print(f"Tiền tố dùng nhiều nhất: {tp[0]} ({tp[1]} khách)")
print(f"Đã ghi ma_{duong.name} và {SO_MA.name}")
