"""Tính hạn chót: python han_chot.py <ngày nhận dd/mm/yyyy> <số ngày làm việc>"""
import sys
from datetime import timedelta

from lich_nghi import (LICH_NGHI, NGAY_LAM_VIEC, cong_ngay_lam_viec,
                       doc_ngay, viet_ngay)

nhan, n = doc_ngay(sys.argv[1]), int(sys.argv[2])
print(f"Nhận hồ sơ {viet_ngay(nhan)}, hạn xử lý {n} ngày làm việc")

# Cách 1: cộng thẳng ngày lịch
print(f"  {f'Cộng {n} ngày lịch':<25}: {viet_ngay(nhan + timedelta(days=n))}")

# Cách 2: chỉ bỏ Thứ Bảy, Chủ nhật, quên ngày lễ
d, con = nhan, n
while con:
    d += timedelta(days=1)
    con -= d.weekday() in NGAY_LAM_VIEC
print(f"  Chỉ bỏ Thứ Bảy, Chủ nhật : {viet_ngay(d)}")

# Cách 3: bỏ cả ngày lễ, nghỉ bù, ngày nghỉ riêng
try:
    han = cong_ngay_lam_viec(nhan, n)
except ValueError as loi:
    sys.exit(f"DỪNG: {loi}.\nHãy nhập thêm lịch nghỉ rồi chạy lại.")
print(f"  Bỏ cả lễ và nghỉ bù      : {viet_ngay(han)}")

print("Các ngày bị bỏ qua trên đường đếm:")
d = nhan
while d < han:
    d += timedelta(days=1)
    if d in LICH_NGHI:
        print(f"  {viet_ngay(d):<22}{LICH_NGHI[d]}")
    elif d.weekday() not in NGAY_LAM_VIEC:
        print(f"  {viet_ngay(d):<22}nghỉ hằng tuần")
