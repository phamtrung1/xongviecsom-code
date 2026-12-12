"""Thử từng hàm nhỏ với vài giá trị khó mà mình biết sẵn đáp án."""
import io
from decimal import ROUND_HALF_UP, Decimal

import pandas as pd

from hoa_don import doc_tien, so_vn, tinh_thue

print("Đọc số tiền:")
for chuoi in ["1250000", "1250000.00", " 980000 "]:
    print(f"  {chuoi!r:14} -> {so_vn(doc_tien(chuoi))}")
try:
    doc_tien("")
except ValueError as loi:
    print(f"  ô trống        -> báo lỗi: {loi}")

print("Làm tròn tiền thuế 10% của 1.234.565 đ (đúng 123.456,5):")
print(f"  hàm round của Python : {round(1234565 * 10 / 100)}")
nua_len = Decimal("123456.5").quantize(Decimal(1), rounding=ROUND_HALF_UP)
print(f"  làm tròn nửa lên     : {nua_len}")
print(f"  hàm tinh_thue        : {tinh_thue(1234565, 10)}")

print("Mã số thuế khi đọc bằng pandas:")
csv = "mst,ten\n0999100011,Giấy Bình Minh\n"
mac_dinh = pd.read_csv(io.StringIO(csv))
dung_chuoi = pd.read_csv(io.StringIO(csv), dtype={"mst": str})
print(f"  mặc định   : {mac_dinh['mst'][0]}")
print(f"  dtype=str  : {dung_chuoi['mst'][0]}")
