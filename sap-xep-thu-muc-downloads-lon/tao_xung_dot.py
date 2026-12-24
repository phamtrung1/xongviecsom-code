"""Giả lập: sau khi sắp xếp, bạn tải lại bản sửa của một hợp đồng, cùng tên
với file cũ đã được chuyển vào thư mục PDF."""
import csv
import hashlib
import os
import random
from datetime import datetime
from pathlib import Path

random.seed(2028)
GOC = Path("Downloads_mau")
TEN = "Hop_dong_thue_van_phong_2027.pdf"
t = datetime(2026, 12, 23, 9, 15)
nd = random.randbytes(4200)
(GOC / TEN).write_bytes(nd)
os.utime(GOC / TEN, (t.timestamp(), t.timestamp()))
with open("anh_chup_goc.csv", "a", newline="", encoding="utf-8") as fh:
    csv.writer(fh).writerow([TEN, hashlib.sha256(nd).hexdigest(),
                             int(t.timestamp()), "bản sửa"])
cu = next((GOC / "Đã sắp xếp").rglob(TEN))
print(f"Tải về {t:%d/%m %H:%M}  {TEN}  (bản sửa)")
print(f"Bản cũ đang nằm ở: {cu.relative_to(GOC)}")
