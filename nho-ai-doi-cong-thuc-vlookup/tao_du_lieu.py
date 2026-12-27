"""Tạo file Excel GIẢ LẬP "đơn hàng tháng 11/2026" của một công ty văn phòng
phẩm giả định, kèm giá trị của các cột công thức VLOOKUP, SUMIF, COUNTIF.

Dữ liệu tổng hợp, tên người là tên giả, seed cố định 109. Cố ý cài 3 chi
tiết rất hay gặp trong file thật để thử bản dịch sang pandas.
"""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from excel_mo_phong import countif, sumif, vlookup_chinh_xac

rd = random.Random(109)
GIA = [  # Mã hàng, Tên hàng, Đơn giá (đồng), số lượng tối đa mỗi đơn
    ("SP01", "Giấy A4 (ram)", 68000, 80), ("SP02", "Bút bi (hộp 20)", 65000, 40),
    ("SP03", "Bìa hồ sơ (xấp 10)", 45000, 40), ("SP04", "Mực máy in laser", 1250000, 8),
    ("SP05", "Kẹp giấy (hộp)", 12000, 50), ("SP06", "Sổ tay A5", 28000, 60),
    ("SP07", "Ghim bấm (hộp)", 9000, 50), ("SP08", "Băng keo trong", 15000, 60),
    ("SP09", "Máy tính cầm tay", 385000, 20), ("SP10", "Ổ cắm điện 6 lỗ", 210000, 15),
    ("SP11", "Bút dạ quang (hộp 10)", 95000, 30), ("SP12", "File còng 7cm", 52000, 40),
    ("SP13", "Giấy note (lốc 12)", 48000, 40), ("SP14", "Bàn phím có dây", 245000, 12),
    ("SP15", "Chuột không dây", 185000, 15),
]
BANG_GIA = [g[:3] for g in GIA] + [("SP09", "Máy tính cầm tay", 420000)]  # lặp mã
NV = ["Nguyễn Thị Hoa", "Trần Văn Bình", "Lê Thu Trang", "Phạm Đức Minh",
      "Võ Thị Ngân", "Đỗ Quang Huy", "Hồ Thanh Tâm"]   # Tâm mới vào, chưa có đơn
NGAY = [date(2026, 11, 1) + timedelta(d) for d in range(30)]
NGAY = [d for d in NGAY if d.weekday() <= 5]           # thứ Hai .. thứ Bảy

don = []
for i in range(1, 241):
    ma, _, _, sl_max = rd.choices(GIA, weights=[9, 8, 7, 4, 6, 6, 6, 6, 5, 4,
                                                5, 5, 5, 3, 4])[0]
    don.append([f"DH{i:04d}", rd.choice(NGAY).strftime("%d/%m/%Y"),
                rd.choice(NV[:6]), ma, rd.randint(1, sl_max)])
don.sort(key=lambda r: (r[1][3:5], r[1][:2], r[0]))
for j, r in enumerate(don, 1):
    r[0] = f"DH{j:04d}"
sp04 = [r for r in don if r[3] == "SP04"]
for r in rd.sample(sp04, 3):
    r[3] = "sp04"                                      # gõ chữ thường

# "Excel tính": Đơn giá = VLOOKUP, Thành tiền = Số lượng x Đơn giá
for r in don:
    r += [vlookup_chinh_xac(r[3], BANG_GIA, 3)]
    r += [r[4] * r[5]]
cot_nv = [r[2] for r in don]
cot_tien = [r[6] for r in don]
tong_hop = [[t, countif(cot_nv, t), sumif(cot_nv, t, cot_tien)] for t in NV]
chi_so = [["Số đơn từ 5 triệu", countif(cot_tien, ">=5000000")],
          ["Tổng doanh số", sum(cot_tien)]]
cong_thuc = [  # lưu dạng chữ, BỎ dấu "=" để file không coi đây là công thức
    ["Đơn hàng", "Đơn giá", "VLOOKUP(D2,'Bảng giá'!A:C,3,FALSE)"],
    ["Đơn hàng", "Thành tiền", "E2*F2"],
    ["Tổng hợp", "Số đơn", "COUNTIF('Đơn hàng'!C:C,A2)"],
    ["Tổng hợp", "Doanh số", "SUMIF('Đơn hàng'!C:C,A2,'Đơn hàng'!G:G)"],
    ["Chỉ số", "Số đơn từ 5 triệu", "COUNTIF('Đơn hàng'!G:G,\">=5000000\")"],
]

Path("du_lieu").mkdir(exist_ok=True)
FILE = "du_lieu/don_hang_T11_2026.xlsx"
with pd.ExcelWriter(FILE) as w:
    pd.DataFrame(don, columns=["Mã đơn", "Ngày", "Nhân viên", "Mã hàng",
                               "Số lượng", "Đơn giá", "Thành tiền"]).to_excel(
        w, sheet_name="Đơn hàng", index=False)
    pd.DataFrame(BANG_GIA, columns=["Mã hàng", "Tên hàng", "Đơn giá"]).to_excel(
        w, sheet_name="Bảng giá", index=False)
    pd.DataFrame(tong_hop, columns=["Nhân viên", "Số đơn", "Doanh số"]).to_excel(
        w, sheet_name="Tổng hợp", index=False)
    pd.DataFrame(chi_so, columns=["Chỉ số", "Giá trị"]).to_excel(
        w, sheet_name="Chỉ số", index=False)
    pd.DataFrame(cong_thuc, columns=["Sheet", "Cột", "Công thức ở dòng 2"]).to_excel(
        w, sheet_name="Công thức", index=False)

so = lambda x: f"{x:,}".replace(",", ".")
print(f"Đã tạo {FILE} (dữ liệu giả lập, seed 109)")
print(f"  Đơn hàng : {len(don)} đơn, {len(NGAY)} ngày làm việc tháng 11/2026")
print(f"  Bảng giá : {len(BANG_GIA)} dòng, {len(GIA)} mã hàng")
print(f"  Tổng hợp : {len(NV)} nhân viên")
print("Giá trị cột công thức = cách Excel tính (VLOOKUP, COUNTIF, SUMIF)")
print(f"  Tổng doanh số     : {so(sum(cot_tien))} đồng")
print(f"  Số đơn từ 5 triệu : {chi_so[0][1]}")
print("Chi tiết cài sẵn để thử bản dịch:")
print(f"  Mã SP09 có 2 dòng giá: {so(385000)} và {so(420000)} đồng")
print("  3 đơn gõ mã hàng chữ thường: sp04")
print(f"  {NV[-1]} mới vào làm, chưa có đơn nào")
