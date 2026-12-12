"""Thử các hàm chuẩn hóa và đặt tên file với vài ô khó, trước khi tách thật."""
import unicodedata

import pandas as pd

from tach_ham import chuan_hoa_chi_nhanh, ten_an_toan, ten_sheet

print("Chuẩn hóa tên chi nhánh:")
mau = pd.Series(["hà nội", "HÀ NỘI", "Hà Nội ", "Hà  Nội",
                 unicodedata.normalize("NFD", "Hà Nội"), "tp. hồ chí minh"])
for a, b in zip(mau, chuan_hoa_chi_nhanh(mau)):
    print(f"  {a!r:<20}{len(a):>2} ký tự -> {b!r}")

print("Tên file an toàn:")
for ten in ["Online/Zalo", 'Đại lý "VIP": miền Bắc', "Cần Thơ ",
            "Báo cáo quý 3?  (bản cuối)..."]:
    print(f"  {ten!r:<34}-> {ten_an_toan(ten)!r}")

dai = "Chi nhánh phía Nam - Khu vực Đồng bằng sông Cửu Long"
print(f"Tên sheet dài {len(dai)} ký tự -> {len(ten_sheet(dai))} ký tự")
print(f"  {ten_sheet(dai)!r}")

try:
    chuan_hoa_chi_nhanh(pd.Series(["Huế"]))
except ValueError as loi:
    print(f"Tên lạ -> dừng: {loi}")
