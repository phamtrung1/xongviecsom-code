"""Xem file khách hàng gốc y nguyên, chưa làm sạch gì cả."""
import unicodedata
from collections import Counter

from openpyxl import load_workbook

ws = load_workbook("du_lieu/khach_hang_T01.xlsx").active
dong = list(ws.iter_rows(min_row=2, values_only=True))
print(f"khach_hang_T01.xlsx: {len(dong)} dòng, cột: {ws['A1'].value} |"
      f" {ws['B1'].value}")
for ten, sdt, tinh, _ in dong[:6]:
    print(f"  {ten!r:<26} {sdt!r:<18} {tinh}")

kieu = Counter(type(d[1]).__name__ for d in dong)
print("Kiểu dữ liệu ở cột số điện thoại:",
      ", ".join(f"{k} {v}" for k, v in sorted(kieu.items())))

tach = sum(not unicodedata.is_normalized("NFC", d[0]) for d in dong)
hoa = sum(d[0].isupper() for d in dong)
thua = sum(d[0] != " ".join(d[0].split()) for d in dong)
print(f"Tên có dấu lưu rời (không phải NFC): {tach}")
print(f"Tên viết hoa toàn bộ: {hoa} | thừa dấu cách: {thua}")

mau = next(d[0] for d in dong if not unicodedata.is_normalized("NFC", d[0]))
nfc = unicodedata.normalize("NFC", mau)
print(f"Cùng một tên, hai cách lưu: {len(mau)} và {len(nfc)} ký tự")
print(f"  {mau} == {nfc} ? {mau == nfc}")
