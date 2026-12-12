"""Tính lại hoa hồng bằng cách khác (vòng lặp thuần Python + Decimal) từ file
gốc, rồi so với sheet "Hoa hồng" trong file Excel mà script chính đã ghi."""
import csv
from decimal import ROUND_FLOOR, Decimal

import pandas as pd

import quy_dinh as qd

ma_hop_le = {r["Mã CTV"] for r in csv.DictReader(
    open(qd.FILE_CTV, encoding="utf-8-sig"))}
thang_nam = qd.THANG.split("/")[::-1]                    # ["2026", "11"]
da_thay, ds = set(), {}
for r in csv.DictReader(open(qd.FILE_DON, encoding="utf-8-sig")):
    if r["Mã đơn"] in da_thay:
        continue
    da_thay.add(r["Mã đơn"])
    ngay = r["Ngày đặt"].split(" ")[0].split("/")        # dd, mm, yyyy
    if ngay[2] != thang_nam[0] or ngay[1] != thang_nam[1]:
        continue
    if r["Mã CTV"] in ma_hop_le and r["Trạng thái"] in qd.TRANG_THAI_TINH:
        ds[r["Mã CTV"]] = ds.get(r["Mã CTV"], 0) + int(r["Tiền hàng"]) - int(r["Giảm giá"])

mong_doi = {}
for ma in ma_hop_le:
    so_tien, tong = ds.get(ma, 0), Decimal(0)
    for tu, den, t in qd.BAC_THANG:
        phan = max(0, min(so_tien, den if den else so_tien) - tu)
        tong += Decimal(phan) * Decimal(t) / 100
    mong_doi[ma] = int(tong.to_integral_value(ROUND_FLOOR))

kq = pd.read_excel("hoa_hong_T11_2026.xlsx", sheet_name="Hoa hồng")
kq = dict(zip(kq["Mã CTV"], kq["Hoa hồng"]))
lech = {m: kq[m] - mong_doi[m] for m in mong_doi if kq[m] != mong_doi[m]}
tong = f"{sum(mong_doi.values()):,}".replace(",", ".")
print(f"Tính lại độc lập {len(mong_doi)} người, tổng {tong} đồng")
print(f"Khớp file Excel: {len(mong_doi) - len(lech)}/{len(mong_doi)} người")
if lech:
    raise SystemExit(f"LỆCH: {lech}")
