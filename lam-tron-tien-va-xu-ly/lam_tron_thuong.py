"""Cách làm quen thuộc: chia theo tỷ lệ, làm tròn TỪNG dòng, rồi cộng lại.
Tương đương cột công thức ROUND(tổng * diện tích / tổng diện tích; 0)."""
from fractions import Fraction

from phan_bo import doc_bang, lam_tron, vn

tong, dong = doc_bang()
w = [Fraction(str(d[2])) for d in dong]
chinh_xac = [Fraction(tong) * x / sum(w) for x in w]
tron = [lam_tron(c) for c in chinh_xac]

print(f"{'Đơn vị':<22}{'Chia chính xác':>16}{'Làm tròn':>14}")
for d, c, t in zip(dong[:5], chinh_xac, tron):
    chinh = f"{int(c):,}".replace(",", ".") + f",{int(c % 1 * 10000):04d}"
    print(f"{d[1]:<22}{chinh:>16}{vn(t):>14}")
print(f"  ... còn {len(dong) - 5} dòng nữa")
print(f"Tổng cần chia     : {vn(tong):>14} đồng")
print(f"Cộng các dòng đã tròn: {vn(sum(tron)):>11} đồng")
print(f"Chênh lệch        : {sum(tron) - tong:>14} đồng")
