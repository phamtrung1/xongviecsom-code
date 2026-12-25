"""Thử riêng hai hàm nhỏ trước khi chạy cả tháng: đọc số tiền và làm tròn."""
from decimal import Decimal

from tinh_loi_nhuan import lam_tron, so_tien

print("Hàm đọc số tiền:")
for chu in ["189.000", "1.250.000", "30.000 đ", "0"]:
    print(f"  {chu!r:<14} -> {so_tien(chu)}")
for chu in ["189,000", "189k", ""]:
    try:
        so_tien(chu)
    except ValueError as loi:
        print(f"  {chu!r:<14} -> LỖI: {loi}")

print("Hàm làm tròn (phí thanh toán 5%):")
for tien in [28_090, 28_110, 47_030]:
    phi = tien * Decimal("0.05")
    print(f"  {tien:>6} x 5% = {str(phi):<8} round(): {round(phi):>5}"
          f"   lam_tron(): {lam_tron(phi):>5}")
