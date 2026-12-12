"""Tạo file đơn hàng GIẢ LẬP của một công ty giả định: 4 chi nhánh, 5 nhóm hàng,
quý 3/2026. Dữ liệu tổng hợp, seed cố định 2057 nên chạy lại ra đúng số cũ.

Cố tình cài 6 dòng bị trống ô Chi nhánh (lỗi nhập liệu hay gặp)."""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

rd = random.Random(2057)
CHI_NHANH = ["Hà Nội", "Đà Nẵng", "TP.HCM", "Cần Thơ"]
TRONG_SO_CN = [3, 2, 4, 2]                       # chi nhánh nào bán nhiều hơn
NHOM = {                                         # nhóm hàng: (giá thấp, giá cao)
    "Văn phòng phẩm": (40_000, 350_000),
    "Đồ điện nhỏ": (150_000, 900_000),
    "Gia dụng": (120_000, 1_200_000),
    "Thiết bị mạng": (250_000, 1_800_000),
    "Phụ kiện": (30_000, 280_000),
}
# mỗi chi nhánh có "gu" bán hàng riêng (thứ tự như NHOM ở trên)
TRONG_SO_NHOM = {
    "Hà Nội": [6, 2, 2, 2, 3],
    "Đà Nẵng": [2, 2, 2, 5, 2],
    "TP.HCM": [2, 2, 3, 2, 6],
    "Cần Thơ": [2, 3, 6, 1, 2],
}
NHAN_VIEN = {
    "Hà Nội": ["Phạm Minh Tuấn", "Lê Thu Hương", "Vũ Đức Anh"],
    "Đà Nẵng": ["Trần Quốc Bảo", "Nguyễn Thị Lan"],
    "TP.HCM": ["Đỗ Hoài Nam", "Bùi Thanh Tâm", "Huỳnh Gia Hân", "Lý Văn Kiệt"],
    "Cần Thơ": ["Võ Ngọc Diệp", "Phan Chí Thanh"],
}
SO_DONG = 600
dau = date(2026, 7, 1)

rows = []
for i in range(1, SO_DONG + 1):
    cn = rd.choices(CHI_NHANH, TRONG_SO_CN)[0]
    nhom = rd.choices(list(NHOM), TRONG_SO_NHOM[cn])[0]
    lo, hi = NHOM[nhom]
    don_gia = round(rd.uniform(lo, hi) / 1000) * 1000
    sl = rd.choice([1, 1, 1, 2, 2, 3, 5])
    ngay = dau + timedelta(days=rd.randint(0, 91))
    rows.append({
        "Mã đơn": f"DH{i:04d}",
        "Ngày": ngay.strftime("%d/%m/%Y"),
        "Chi nhánh": cn,
        "Nhóm hàng": nhom,
        "Nhân viên": rd.choice(NHAN_VIEN[cn]),
        "Số lượng": sl,
        "Doanh thu": don_gia * sl,
    })

df = pd.DataFrame(rows)
bi_trong = rd.sample(range(SO_DONG), 6)          # 6 dòng quên nhập chi nhánh
df.loc[bi_trong, "Chi nhánh"] = None

Path("du_lieu").mkdir(exist_ok=True)
df.to_csv("du_lieu/don_hang_Q3_2026.csv", index=False, encoding="utf-8-sig")

print("Đã tạo du_lieu/don_hang_Q3_2026.csv (dữ liệu giả lập, seed 2057)")
print(f"  Số dòng đơn hàng : {len(df):,}".replace(",", "."))
print(f"  Chi nhánh        : {df['Chi nhánh'].nunique()} (+ {df['Chi nhánh'].isna().sum()} dòng bị trống)")
print(f"  Nhóm hàng        : {df['Nhóm hàng'].nunique()}")
ngay = pd.to_datetime(df["Ngày"], format="%d/%m/%Y")
print(f"  Từ ngày          : {ngay.min():%d/%m/%Y} đến {ngay.max():%d/%m/%Y}")
print(f"  Tổng doanh thu   : {int(df['Doanh thu'].sum()):,} đồng".replace(",", "."))
