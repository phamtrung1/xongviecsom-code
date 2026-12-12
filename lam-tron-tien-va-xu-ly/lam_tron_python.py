"""Hàm round của Python không làm tròn như hàm ROUND của Excel."""
from decimal import ROUND_HALF_UP, Decimal

print("round() có sẵn của Python:")
for x in (0.5, 1.5, 2.5, 3.5):
    print(f"  round({x}) = {round(x)}")
print("Số thực nhị phân không biểu diễn đúng 2,675:")
print(f"  round(2.675, 2) = {round(2.675, 2)}")
print(f"  Decimal(2.675)  = {Decimal(2.675)}")
print("Cộng số thực:")
print(f"  0.1 + 0.2 = {0.1 + 0.2!r}")
print("Decimal, làm tròn nửa lên từ chuỗi số:")
nua_len = Decimal(1)
for s in ("0.5", "1.5", "2.5", "3.5"):
    print(f"  {s} -> {Decimal(s).quantize(nua_len, rounding=ROUND_HALF_UP)}")
print(f"  2.675 -> {Decimal('2.675').quantize(Decimal('0.01'), ROUND_HALF_UP)}")
