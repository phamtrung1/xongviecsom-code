"""Xem từng tháng của MỘT tài sản để hiểu cách tính.

Chạy:  python mot_tai_san.py TS022
"""
import calendar
import sys

import quy_dinh as qd
from khau_hao import doc_file, luy_ke, muc_thang, phan_thang, vn

ma = sys.argv[1] if len(sys.argv) > 1 else "TS022"
bang = doc_file("du_lieu/ds_tai_san_2026.csv")
r = next(bang[bang["ma"] == ma].itertuples())
so_thang = int(r.so_nam) * 12
print(f"{r.ma} {r.ten}")
print(f"Nguyên giá {vn(r.gia_tri)} đồng · {int(r.so_nam)} năm = {so_thang} tháng"
      f" · dùng từ {r.ngay_sd:%d/%m/%Y}")
le = f"{r.gia_tri / so_thang:,.2f}".replace(",", "_").replace(".", ",")
print(f"Mức đủ tháng: {vn(r.gia_tri)} / {so_thang} = {le.replace('_', '.')}")
print(f"{'Tháng':<9}{'Phần tháng':>11}{'Khấu hao':>13}{'Lũy kế':>14}")
for t in range(1, 13):
    p = phan_thang(r, qd.NAM, t)
    if p == 0:
        continue
    n = calendar.monthrange(qd.NAM, t)[1]
    phan = "đủ" if p == 1 else f"{p * n}/{n} ngày"
    print(f"{t:02d}/{qd.NAM:<6}{phan:>11}{vn(muc_thang(r, qd.NAM, t)):>13}"
          f"{vn(luy_ke(r, qd.NAM, t)):>14}")
print(f"Cộng năm {qd.NAM}: "
      f"{vn(sum(muc_thang(r, qd.NAM, t) for t in range(1, 13)))} đồng")
