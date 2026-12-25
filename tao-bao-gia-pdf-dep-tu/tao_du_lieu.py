"""Tạo bang_gia.xlsx và yeu_cau_bao_gia.xlsx cho shop giả định Gốm Mộc An.

Dữ liệu tổng hợp với seed cố định, không lấy từ shop hay khách hàng thật.
"""
import random
from datetime import date, timedelta

from openpyxl import Workbook

random.seed(3907)
SAN_PHAM = [  # mã, tên, đơn vị, giá bán lẻ (đồng)
    ("CO-01", "Cốc sứ men lam 350 ml", "cái", 65_000),
    ("CO-02", "Cốc quai tròn men rạn", "cái", 72_000),
    ("CO-03", "Ly sứ trắng in logo", "cái", 89_000),
    ("CO-04", "Cốc espresso kèm đĩa", "bộ", 95_000),
    ("CO-05", "Ly sứ có nắp tre", "cái", 110_000),
    ("CO-06", "Cốc men hỏa biến 300 ml", "cái", 125_000),
    ("CO-07", "Cốc đôi men mờ", "cặp", 180_000),
    ("DI-01", "Đĩa tròn 20 cm men trắng", "cái", 58_000),
    ("DI-02", "Đĩa oval 28 cm", "cái", 135_000),
    ("DI-03", "Đĩa lá sen 24 cm", "cái", 98_000),
    ("DI-04", "Đĩa chấm 9 cm", "cái", 18_000),
    ("DI-05", "Đĩa vuông 22 cm men lam", "cái", 115_000),
    ("BA-01", "Bát cơm 11 cm", "cái", 32_000),
    ("BA-02", "Tô mì 18 cm men rạn", "cái", 85_000),
    ("BA-03", "Bát chè 9 cm", "cái", 28_000),
    ("BA-04", "Tô salad 22 cm", "cái", 145_000),
    ("BA-05", "Bát canh 15 cm có quai", "cái", 69_000),
    ("AM-01", "Bộ ấm trà 6 chén men lam", "bộ", 450_000),
    ("AM-02", "Ấm trà dáng tròn 600 ml", "cái", 260_000),
    ("AM-03", "Bộ ấm chén men rạn cổ", "bộ", 520_000),
    ("AM-04", "Chén trà 60 ml", "cái", 22_000),
    ("LO-01", "Lọ hoa cổ cao 25 cm", "cái", 240_000),
    ("LO-02", "Lọ hoa mini để bàn", "cái", 75_000),
    ("LO-03", "Bình hoa men hỏa biến 30 cm", "cái", 390_000),
    ("LO-04", "Lọ cắm hoa khô dáng lục bình", "cái", 185_000),
    ("KH-01", "Khay tre đựng chén", "cái", 120_000),
    ("KH-02", "Khay sứ chữ nhật 30 cm", "cái", 165_000),
    ("KH-03", "Gác đũa sứ hình cá", "cái", 15_000),
    ("KH-04", "Hũ gia vị có nắp", "cái", 48_000),
    ("KH-05", "Bình nước sứ 1 lít", "cái", 210_000),
]
KHACH = [  # khách hàng giả định, nơi giao, kiểu khách
    ("Quán cà phê Lá Me", "Đà Nẵng", "si"),
    ("Homestay Đồi Thông", "Lâm Đồng", "si"),
    ("Chị Lê Thu Hà", "Hà Nội", "le"),
    ("Nhà hàng chay An Nhiên", "Huế", "si"),
    ("Công ty TNHH Quà Tặng Mẫu", "TP.HCM", "si"),
    ("Tiệm bánh Mây Trắng", "Cần Thơ", "si"),
    ("Nhà hàng Bếp Quê", "Hải Phòng", "lon"),
    ("Anh Trần Minh Khoa", "Quảng Ninh", "le"),
    ("Quán trà Sen Hồ", "Hà Nội", "si"),
    ("Chuỗi cà phê Góc Phố", "TP.HCM", "si"),
    ("Khách sạn Biển Xanh", "Khánh Hòa", "si"),
    ("Chị Võ Ngọc Trâm", "Nghệ An", "le"),
]
SO_LUONG = {"le": [1, 2, 4, 6], "si": [6, 10, 12, 20, 24, 30],
            "lon": [10, 20, 30, 40, 50]}

# 1) Bảng giá: mỗi sản phẩm một dòng
wb = Workbook()
ws = wb.active
ws.title = "Bảng giá"
ws.append(["Mã SP", "Tên sản phẩm", "Đơn vị", "Giá bán lẻ", "Tình trạng"])
for ma, ten, dvt, gia in SAN_PHAM:
    ws.append([ma, ten, dvt, gia, "Còn hàng"])
ws["E21"] = "Ngừng bán"            # AM-03: hết mẫu, không nhận đơn
ws["D26"] = "185.000"              # LO-04: giá bị lưu dạng chữ
for o in ws["D"][1:]:
    o.number_format = "#,##0"
wb.save("bang_gia.xlsx")

# 2) Yêu cầu báo giá: mỗi món khách hỏi là một dòng
ban_duoc = [sp[0] for sp in SAN_PHAM if sp[0] != "AM-03"]
dong = []
ngay = date(2026, 12, 1)
for i, (khach, noi_giao, kieu) in enumerate(KHACH, 1):
    ngay += timedelta(days=random.choice([0, 1, 1, 2]))
    so_mon = 26 if kieu == "lon" else random.randint(3, 7)
    for ma in sorted(random.sample(ban_duoc, so_mon)):
        sl = random.choice(SO_LUONG[kieu])
        dong.append([f"BG-{i:03d}", ngay, khach, noi_giao, ma, sl])
dong.insert(next(i for i, d in enumerate(dong) if d[0] == "BG-005"),
            [*dong[[d[0] for d in dong].index("BG-004")][:4], "AM-03", 2])
dong.append([*dong[[d[0] for d in dong].index("BG-010")][:4], "LO-12", 12])
# Mã hàng gõ tay không thống nhất, như khi chép từ tin nhắn của khách
for vi_tri, sua in [(2, lambda m: " " + m.lower()), (9, lambda m: m + " "),
                    (16, lambda m: m.replace("-", " ")),
                    (40, lambda m: m.title())]:
    dong[vi_tri][4] = sua(dong[vi_tri][4])

wb = Workbook()
ws = wb.active
ws.title = "Yêu cầu"
ws.append(["Mã báo giá", "Ngày", "Khách hàng", "Nơi giao", "Mã SP",
           "Số lượng"])
for d in dong:
    ws.append(d)
for o in ws["B"][1:]:
    o.number_format = "DD/MM/YYYY"
wb.save("yeu_cau_bao_gia.xlsx")

print(f"bang_gia.xlsx: {len(SAN_PHAM)} sản phẩm")
print(f"yeu_cau_bao_gia.xlsx: {len(KHACH)} yêu cầu báo giá, {len(dong)} dòng")
print("Ô cài sẵn để thử script:")
print("  Bảng giá  LO-04  giá lưu dạng chữ '185.000'")
print("  Bảng giá  AM-03  tình trạng 'Ngừng bán'")
for d in dong:
    if d[4] != d[4].strip().upper() or " " in d[4] or d[4] == "LO-12":
        print(f"  Yêu cầu  {d[0]}  mã SP {d[4]!r}")
