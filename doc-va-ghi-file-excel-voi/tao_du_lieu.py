"""Tạo dữ liệu mẫu: sổ xuất kho văn phòng phẩm quý 3/2026 của một công ty
giả định. Dữ liệu tổng hợp, seed cố định: chạy lại luôn ra đúng như cũ."""
import random
import sys
from datetime import date, timedelta
from pathlib import Path

import openpyxl
import pandas as pd
from openpyxl.styles import Font

random.seed(72)
Path("du_lieu").mkdir(exist_ok=True)
FILE = "du_lieu/xuat_kho_Q3_2026.xlsx"

PHONG_BAN = {"Kế toán": 6, "Nhân sự": 4, "Kinh doanh": 9, "Kho vận": 5,
             "Hành chính": 3}                       # phòng ban: số nhân viên
HANG = [("Giấy A4 70gsm", "ram", 76000), ("Bút bi xanh", "hộp", 48000),
        ("Bìa hồ sơ nhựa", "cái", 6500), ("Kẹp giấy 32mm", "hộp", 14000),
        ("Hộp mực in laser", "hộp", 650000), ("Sổ tay A5", "quyển", 28000),
        ("Băng keo trong 5cm", "cuộn", 17000), ("Ghim bấm số 10", "hộp", 9000),
        ("Bút dạ quang", "cây", 11000), ("Nước rửa tay 500ml", "chai", 45000)]
COT = ["Ngày", "Số phiếu", "Phòng ban", "Mã NV", "Mặt hàng", "ĐVT", "SL",
       "Đơn giá", "Thành tiền", "Ghi chú"]

ma_nv, so = {}, 10101
for pb, n in PHONG_BAN.items():
    ma_nv[pb] = list(range(so, so + n))
    so += 100

wb = openpyxl.Workbook()
wb.remove(wb.active)
dem = {"dong": 0, "trong_ma": 0, "gach": 0, "tien": 0}
for thang in (7, 8, 9):
    ws = wb.create_sheet(f"Tháng {thang}")
    ws.append(["CÔNG TY TNHH MINH AN (giả định)"])
    ws.append([f"SỔ XUẤT KHO VĂN PHÒNG PHẨM - THÁNG {thang}/2026"])
    ws.append(["Đơn vị tính tiền: đồng"])
    ws.append(COT)
    ngay, phieu, tong = date(2026, thang, 1), 0, 0
    while ngay.month == thang:
        for _ in range(random.choice([0, 1, 2, 2, 3]) if ngay.weekday() < 5 else 0):
            phieu += 1
            pb = random.choice(list(PHONG_BAN))
            nv = random.choice(ma_nv[pb]) if random.random() > 0.06 else None
            for hang, dvt, gia in random.sample(HANG, random.randint(1, 4)):
                sl = random.randint(1, 3) if gia > 100000 else random.randint(2, 20)
                tang = random.random() < 0.03            # hàng tặng kèm, chưa có giá
                tien = None if tang else sl * gia
                o_ngay = ngay.strftime("%d/%m/%Y") if thang == 9 else ngay
                ws.append([o_ngay, f"PX{thang:02d}-{phieu:03d}", pb, nv, hang,
                           dvt, sl, "-" if tang else gia, tien,
                           "Hàng tặng kèm" if tang else None])
                if thang != 9:
                    ws.cell(ws.max_row, 1).number_format = "DD/MM/YYYY"
                dem["dong"] += 1
                dem["trong_ma"] += nv is None
                dem["gach"] += tang
                tong += tien or 0
        ngay += timedelta(days=1)
    ws.append([None] * 4 + ["Tổng cộng"] + [None] * 3 + [tong])
    ws.cell(ws.max_row, 5).font = Font(bold=True)
    dem["tien"] += tong
gc = wb.create_sheet("Ghi chú")
gc.append(["Sổ do phòng Hành chính cập nhật hằng ngày."])
gc.append(["Tháng 9 nhập ngày bằng cách gõ tay."])
wb.save(FILE)


def so_vn(n):
    return f"{n:,}".replace(",", ".")


print(f"Python {sys.version.split()[0]} · pandas {pd.__version__}"
      f" · openpyxl {openpyxl.__version__}")
print(f"Đã tạo {FILE} (dữ liệu giả lập, seed 72)")
print(f"  Sheet: {', '.join(wb.sheetnames)}")
for ws in wb.worksheets[:3]:
    print(f"  {ws.title}: {ws.max_row - 5} dòng hàng, có 3 dòng tiêu đề phụ"
          " và 1 dòng Tổng cộng")
print(f"  Tổng: {so_vn(dem['dong'])} dòng hàng · {so_vn(dem['tien'])} đồng")
print(f"  Lỗi cài sẵn: {dem['trong_ma']} ô Mã NV trống · {dem['gach']} ô"
      " Đơn giá ghi '-'")
print("               ngày tháng 9 gõ dạng chữ, không phải ô ngày")
print("Sheet 'Tháng 9' y nguyên, 6 dòng đầu, cột A-D ('...' là ô chữ):")
for i, dong in enumerate(wb["Tháng 9"].iter_rows(max_row=6, max_col=4,
                                                   values_only=True), 1):
    o = [repr(v) if isinstance(v, str) else str(v or "") for v in dong]
    print(f"  Dòng {i}: " + " | ".join(x for x in o if x)[:66])
