"""Tạo file đơn hàng GIẢ LẬP của một shop nhỏ: 420 đơn, tháng 10/2026.

Dữ liệu tổng hợp (tên người là tên giả), seed cố định 8080, nên chạy lại
lúc nào cũng ra đúng các con số. Cố tình cài sẵn nhiều kiểu "ô thiếu" hay
gặp: ô trống, ô chỉ có dấu cách, dấu gạch, chữ "N/A"... để thử script.
"""
import random
from collections import Counter
from datetime import date
from pathlib import Path

import pandas as pd

import quy_dinh as qd

rd = random.Random(8080)
HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi", "Đỗ",
      "Ngô", "Dương", "Lý", "Phan", "Mai", "Tạ", "Lương", "Đinh", "Cao"]
DEM = ["Văn", "Thị", "Minh", "Thu", "Quốc", "Ngọc", "Hữu", "Thanh", "Gia"]
TEN = ["An", "Bình", "Châu", "Dũng", "Giang", "Hạnh", "Khoa", "Linh",
       "Nhung", "Oanh", "Phát", "Quân", "Sương", "Tâm", "Vy", "Yến"]
SAN_PHAM = {"Áo thun cotton": 159000, "Quần jean nữ": 389000,
            "Túi vải canvas": 129000, "Mũ lưỡi trai": 89000,
            "Giày thể thao": 549000, "Ví da nhỏ": 219000,
            "Balo laptop": 459000, "Tất cổ cao": 39000}
TINH = ["HN", "HCM", "DN", "HP", "CT", "NA", "BD"]   # NA = Nghệ An
TRONG_SO = [28, 30, 10, 8, 7, 12, 5]
NHAN_VIEN = ["Lan", "Hải", "Phương", "Quang", "Thu"]
GHI_CHU = ["Giao giờ hành chính", "Gọi trước khi giao", "Khách quen",
           "Đổi size nếu không vừa"]
CACH_VIET = ["", "   ", "-", "N/A", "chưa có", "?", "null"]
TRONG_SO_VIET = [5, 2, 2, 1, 1, 1, 1]
N = 420

ngay = sorted(rd.randint(1, 31) for _ in range(N))
rows = []
for i in range(N):
    sp = rd.choice(list(SAN_PHAM))
    gia = SAN_PHAM[sp]
    if rd.random() < 0.15:                       # thỉnh thoảng giảm giá
        gia = round(gia * 0.9 / 1000) * 1000
    rows.append({
        "Mã đơn": f"DH{1001 + i}",
        "Ngày đặt": date(2026, 10, ngay[i]).strftime("%d/%m/%Y"),
        "Khách hàng": f"{rd.choice(HO)} {rd.choice(DEM)} {rd.choice(TEN)}",
        "Mã tỉnh": rd.choices(TINH, TRONG_SO)[0],
        "Sản phẩm": sp,
        "Số lượng": rd.choices([1, 2, 3, 4], [60, 25, 10, 5])[0],
        "Đơn giá": gia,
        "Nhân viên": rd.choice(NHAN_VIEN),
        "Ghi chú": rd.choice(GHI_CHU) if rd.random() < 0.2 else "",
    })

# 6 đơn hàng tặng kèm: đơn giá 0 là HỢP LỆ, không phải ô thiếu
dong = list(range(N))
rd.shuffle(dong)
tang, con_lai = dong[:6], dong[6:]
for i in tang:
    rows[i]["Đơn giá"] = 0
    rows[i]["Ghi chú"] = "Hàng tặng kèm"

# Cài ô thiếu: mỗi cột bắt buộc một số ô, cách viết chọn ngẫu nhiên
SO_O = {"Ngày đặt": 9, "Khách hàng": 15, "Mã tỉnh": 11, "Sản phẩm": 6,
        "Số lượng": 17, "Đơn giá": 12}
dung = Counter()
for cot, k in SO_O.items():
    for i in rd.sample(con_lai, k):
        v = rd.choices(CACH_VIET, TRONG_SO_VIET)[0]
        rows[i][cot] = v
        dung[v] += 1

# Cài 4 ô đơn giá viết kiểu "150k" (có chữ, không phải số)
chu_trong_gia = ["150k", "99k", "250k", "tặng"]
da_thieu = {i for i in range(N) if rows[i]["Đơn giá"] in CACH_VIET}
ung_vien = [i for i in con_lai if i not in da_thieu]
for i, v in zip(rd.sample(ung_vien, 4), chu_trong_gia):
    rows[i]["Đơn giá"] = v

df = pd.DataFrame(rows, columns=qd.COT)
Path("du_lieu").mkdir(exist_ok=True)
df.to_csv("du_lieu/don_hang_T10_2026.csv", index=False, encoding="utf-8-sig")
# Bản .xlsx cùng dữ liệu: số hợp lệ là số thật, ô trống là ô trống
df.to_excel("du_lieu/don_hang_T10_2026.xlsx", index=False)

tong = sum(dung.values())
print("Đã tạo du_lieu/don_hang_T10_2026.csv và bản .xlsx cùng dữ liệu")
print("(dữ liệu giả lập, tên người là tên giả, seed 8080)")
print(f"{N} đơn hàng, {len(qd.COT)} cột, từ 01/10 đến 31/10/2026")
print("Ô thiếu cài sẵn trong 6 cột bắt buộc:")
for cot, k in SO_O.items():
    print(f"  {cot:<12}{k:>3} ô")
print(f"  Tổng cộng   {tong:>3} ô, gồm các cách viết:")
nhan = {"": "ô trống hẳn", "   ": "chỉ có dấu cách"}
ds = [f"{nhan.get(v, repr(v))} {dung[v]}" for v in CACH_VIET]
print("   ", ", ".join(ds[:3]))
print("   ", ", ".join(ds[3:]))
print(f"Đơn giá viết kiểu '150k' (không phải số): {len(chu_trong_gia)} ô")
print(f"Đơn hàng tặng kèm, đơn giá 0 (hợp lệ)   : {len(tang)} đơn")
print(f"Mã tỉnh NA (Nghệ An) hợp lệ             : "
      f"{sum(r['Mã tỉnh'] == 'NA' for r in rows)} đơn")
print(f"Ghi chú để trống (không bắt buộc)       : "
      f"{sum(r['Ghi chú'] == '' for r in rows)} đơn")
