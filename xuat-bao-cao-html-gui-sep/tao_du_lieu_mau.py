"""Tạo file Excel bán hàng mẫu (dữ liệu giả lập, seed cố định).

Công ty giả định: Công ty TNHH Phân phối Bình An, bán đồ gia dụng nhỏ.
File có 2 sheet: "Đơn hàng" (tháng 10 và 11/2026) và "Mục tiêu" (tháng 11).
"""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

random.seed(58)

NHAN_VIEN = {  # tên: mục tiêu doanh thu tháng 11 (đồng)
    "Nguyễn Thị Hạnh": 120_000_000,
    "Trần Quốc Bảo": 110_000_000,
    "Lê Minh Châu": 105_000_000,
    "Phạm Văn Dũng": 115_000_000,
    "Võ Thanh Hà": 100_000_000,
    "Đặng Hoàng Nam": 95_000_000,
}
KHACH = [
    "Gia dụng Hòa & Bình", "Đại lý Tân Phú <chi nhánh 2>",
    "Tạp hóa \"Cô Sáu\"", "Điện máy Phú Thịnh", "Siêu thị mini An Khang",
    "Cửa hàng Thiên Ân", "Gia dụng Kim Long", "Tạp hóa Bà Năm",
    "Điện máy Hoàng Gia", "Cửa hàng Minh Tâm", "Đại lý Biên Hòa số 3",
    "Siêu thị mini Lộc Phát",
]
NHOM = {  # nhóm hàng: (đơn giá thấp, đơn giá cao) mỗi đơn
    "Nồi cơm điện": (3_000_000, 14_000_000),
    "Quạt và máy lạnh mini": (2_500_000, 12_000_000),
    "Máy xay, ép": (1_500_000, 8_000_000),
    "Bình đun, ấm điện": (1_000_000, 6_000_000),
    "Phụ kiện": (400_000, 3_000_000),
}
TRONG_SO_NHOM = [30, 25, 20, 15, 10]

dong = []
ngay = date(2026, 10, 1)
ma = 1
while ngay <= date(2026, 11, 30):
    if ngay.weekday() != 6:  # nghỉ chủ nhật
        for _ in range(random.randint(2, 5)):
            nhom = random.choices(list(NHOM), TRONG_SO_NHOM)[0]
            thap, cao = NHOM[nhom]
            tien = round(random.randint(thap, cao), -3)
            cu = (date(2026, 11, 30) - ngay).days > 14
            r = random.random()
            if cu or r < 0.6:
                thu = tien if random.random() < 0.9 else round(tien * 0.5, -3)
            else:
                thu = 0 if r < 0.85 else round(tien * 0.4, -3)
            dong.append({
                "Ngày": ngay, "Mã đơn": f"BA{ma:04d}",
                "Khách hàng": random.choice(KHACH),
                "Nhân viên": random.choice(list(NHAN_VIEN)),
                "Nhóm hàng": nhom, "Doanh thu": int(tien), "Đã thu": int(thu),
            })
            ma += 1
    ngay += timedelta(days=1)

don = pd.DataFrame(dong)
muc_tieu = pd.DataFrame({"Nhân viên": list(NHAN_VIEN),
                         "Mục tiêu": list(NHAN_VIEN.values())})

Path("du_lieu").mkdir(exist_ok=True)
duong_dan = "du_lieu/ban_hang_T10_T11_2026.xlsx"
with pd.ExcelWriter(duong_dan) as ghi:
    don.to_excel(ghi, sheet_name="Đơn hàng", index=False)
    muc_tieu.to_excel(ghi, sheet_name="Mục tiêu", index=False)

t10 = don[don["Ngày"] < date(2026, 11, 1)]
print(f"Đã tạo {duong_dan}")
print(f"  Sheet Đơn hàng: {len(don)} dòng ({len(t10)} đơn tháng 10, "
      f"{len(don) - len(t10)} đơn tháng 11)")
print(f"  Sheet Mục tiêu: {len(muc_tieu)} nhân viên")
print(f"  Khách hàng: {don['Khách hàng'].nunique()} · "
      f"nhóm hàng: {don['Nhóm hàng'].nunique()}")
