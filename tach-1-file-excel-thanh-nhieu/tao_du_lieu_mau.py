"""Tạo file Excel mẫu: đơn hàng tháng 10/2026 của một công ty giả định.

Dữ liệu tổng hợp, seed cố định. Cố ý cài vào những lỗi hay gặp khi tách file:
tên chi nhánh gõ nhiều kiểu, đơn chưa có nhân viên, kênh bán có dấu gạch chéo.
"""
import random
import unicodedata
from collections import Counter
from datetime import date

from openpyxl import Workbook
from openpyxl.styles import Font

from cau_hinh import CHI_NHANH, COT_BAT_BUOC

rng = random.Random(2026)
SO_DON = 960

NHAN_VIEN = {
    "Hà Nội": ["Nguyễn Văn Hùng", "Trần Thị Mai", "Lê Quang Huy",
               "Phạm Thu Hà"],
    "TP. Hồ Chí Minh": ["Võ Minh Tuấn", "Đặng Thị Lan", "Bùi Quốc Khánh",
                        "Hoàng Ngọc Anh"],
    "Đà Nẵng": ["Đỗ Thanh Tùng", "Ngô Thị Hương", "Dương Văn Phúc",
                "Lý Bảo Trân"],
    "Cần Thơ": ["Huỳnh Văn Nam", "Phan Thị Cẩm", "Trương Minh Khoa",
                "Mai Thị Yến"],
    "Hải Phòng": ["Vũ Đức Thắng", "Đinh Thị Hoa", "Lương Văn Sơn",
                  "Tạ Thu Trang"],
}
MA_CN = {"Hà Nội": "HN", "TP. Hồ Chí Minh": "HCM", "Đà Nẵng": "DN",
         "Cần Thơ": "CT", "Hải Phòng": "HP"}
TRONG_SO_CN = [28, 32, 16, 12, 12]
KENH = ["Cửa hàng", "Online/Zalo", "Đại lý"]
TRONG_SO_KENH = [50, 30, 20]
# (sản phẩm, đơn giá, số lượng nhỏ nhất, lớn nhất)
SAN_PHAM = [
    ("Giấy A4 (thùng)", 285_000, 5, 60),
    ("Mực in (hộp)", 650_000, 2, 30),
    ("Ghế văn phòng", 1_950_000, 1, 12),
    ("Máy in laser", 3_490_000, 1, 6),
    ("Bàn họp (bộ)", 6_800_000, 1, 4),
    ("Máy chiếu", 9_500_000, 1, 3),
]
TRONG_SO_SP = [30, 25, 20, 12, 8, 5]

nhan_vien = []  # (chi nhánh, mã NV, tên)
for cn, ds in NHAN_VIEN.items():
    for k, ten in enumerate(ds, 1):
        nhan_vien.append((cn, f"{MA_CN[cn]}{k:02d}", ten))

ngay = sorted(rng.randint(1, 31) for _ in range(SO_DON))
dong = []
for i, d in enumerate(ngay, 1):
    cn = rng.choices(CHI_NHANH, TRONG_SO_CN)[0]
    _, ma, ten = rng.choice([n for n in nhan_vien if n[0] == cn])
    sp, gia, lo, hi = rng.choices(SAN_PHAM, TRONG_SO_SP)[0]
    sl = rng.randint(lo, hi)
    dong.append([f"DH-2610-{i:04d}", date(2026, 10, d), cn, ma, ten,
                 rng.choices(KENH, TRONG_SO_KENH)[0], sp, sl, sl * gia])

# Lỗi 1: tên chi nhánh gõ nhiều kiểu (hoa/thường, thừa dấu cách, Unicode NFD)
KIEU = {
    "viết thường": lambda t: t.lower(),
    "viết hoa": lambda t: t.upper(),
    "thừa dấu cách cuối": lambda t: t + " ",
    "hai dấu cách": lambda t: t.replace(" ", "  "),
    "Unicode dựng sẵn khác": lambda t: unicodedata.normalize("NFD", t),
}
dem_kieu = Counter()
for k in rng.sample(range(SO_DON), 48):
    ten_kieu = rng.choice(list(KIEU))
    dong[k][2] = KIEU[ten_kieu](dong[k][2])
    dem_kieu[ten_kieu] += 1

# Lỗi 2: đơn chưa phân công nhân viên (ô trống)
chua_pc = rng.sample(range(SO_DON), 14)
for k in chua_pc:
    dong[k][3] = dong[k][4] = None

wb = Workbook()
ws = wb.active
ws.title = "Đơn hàng"
ws.append(COT_BAT_BUOC)
for o in ws[1]:
    o.font = Font(bold=True)
for r in dong:
    ws.append(r)
for o in ws["B"][1:]:
    o.number_format = "DD/MM/YYYY"
for o in ws["I"][1:]:
    o.number_format = "#,##0"
wb.save("don_hang_thang_10.xlsx")


def so_vn(n):
    return f"{n:,}".replace(",", ".")


print(f"Đã tạo don_hang_thang_10.xlsx: {so_vn(SO_DON)} đơn, tháng 10/2026")
print(f"Tổng doanh thu: {so_vn(sum(r[8] for r in dong))} đồng")
print(f"{len(CHI_NHANH)} chi nhánh, {len(nhan_vien)} nhân viên, "
      f"{len(KENH)} kênh bán")
print("Lỗi cài sẵn:")
print(f"  {sum(dem_kieu.values())} dòng gõ tên chi nhánh khác kiểu chuẩn:")
for ten_kieu, n in dem_kieu.most_common():
    print(f"    {ten_kieu}: {n}")
print(f"  {len(chua_pc)} dòng chưa có nhân viên (ô trống)")
print("  kênh bán có tên Online/Zalo chứa dấu gạch chéo")
