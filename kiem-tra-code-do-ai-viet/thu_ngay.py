"""Cùng 4 chuỗi ngày trong file, 3 cách đọc cho 3 kết quả khác nhau."""
import pandas as pd

ngay = pd.read_csv("don_hang_T11.csv", dtype=str)["Ngày"]
mau = ngay[ngay.isin(["01/11/2026", "05/11/2026", "13/11/2026", "02/12/2026"])]
mau = mau.drop_duplicates()
print("Chuỗi gốc:        ", "  ".join(mau))

print("Cách 1, không ghi định dạng:")
try:
    pd.to_datetime(ngay)
except ValueError as e:
    print("  BÁO LỖI:", str(e).splitlines()[0].split(". You")[0])

print("Cách 2, format='mixed' (sửa cho hết báo lỗi):")
kq = pd.to_datetime(mau, format="mixed")
print("  đọc thành (ngày/tháng):", "  ".join(f"{x:%d/%m}" for x in kq))

print("Cách 3, format='%d/%m/%Y' (ghi rõ ngày trước tháng):")
kq = pd.to_datetime(mau, format="%d/%m/%Y")
print("  đọc thành (ngày/tháng):", "  ".join(f"{x:%d/%m}" for x in kq))
