"""Tạo dữ liệu GIẢ LẬP: danh sách nhân viên và ngày đăng ký nghỉ (seed cố định)."""
import calendar
import csv
import os
import random

from quy_dinh import FILE_NGHI, FILE_NHAN_VIEN, NAM, THANG

rng = random.Random(2027)
os.makedirs("du_lieu", exist_ok=True)

NHAN_VIEN = [
    ("NV01", "Nguyễn Thị Hoa", "Có"), ("NV02", "Trần Minh Khang", "Có"),
    ("NV03", "Lê Thu Trang", "Có"), ("NV04", "Phạm Đức Anh", "Có"),
    ("NV05", "Hoàng Thị Mai", "Không"), ("NV06", "Vũ Quốc Bảo", "Có"),
    ("NV07", "Đỗ Ngọc Hân", "Có"), ("NV08", "Bùi Văn Tài", "Có"),
]
with open(FILE_NHAN_VIEN, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Mã NV", "Họ tên", "Làm ca đêm"])
    w.writerows(NHAN_VIEN)

so_ngay = calendar.monthrange(NAM, THANG)[1]
ly_do = ["Việc gia đình", "Đi khám bệnh", "Thi học kỳ", "Đám cưới người thân",
         "Về quê", "Việc cá nhân"]
dong, dem_ngay = [], {}
for ma, _, _ in NHAN_VIEN:
    for d in sorted(rng.sample(range(2, so_ngay + 1), rng.randint(1, 3))):
        cuoi_tuan = calendar.weekday(NAM, THANG, d) >= 5
        if dem_ngay.get(d, 0) >= (1 if cuoi_tuan else 2):   # hạn mức duyệt
            continue
        dem_ngay[d] = dem_ngay.get(d, 0) + 1
        dong.append([ma, f"{d:02d}/{THANG:02d}/{NAM}", rng.choice(ly_do)])
with open(FILE_NGHI, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Mã NV", "Ngày nghỉ", "Lý do"])
    w.writerows(dong)

print(f"Đã tạo {FILE_NHAN_VIEN}: {len(NHAN_VIEN)} nhân viên "
      f"({sum(x[2] == 'Không' for x in NHAN_VIEN)} người không làm ca đêm)")
print(f"Đã tạo {FILE_NGHI}: {len(dong)} ngày đăng ký nghỉ "
      f"của {len({x[0] for x in dong})} người")
print("Hạn mức duyệt nghỉ: ngày thường 2 người, cuối tuần 1 người")
print(f"Tháng {THANG:02d}/{NAM}: {so_ngay} ngày, seed 2027, dữ liệu giả lập")
