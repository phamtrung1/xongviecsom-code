"""Tạo dữ liệu mẫu cho bài đối soát COD.

- don_hang.xlsx: 120 đơn COD do cửa hàng giả định tự ghi lại.
- doi_soat_dvvc_a.csv: bảng kê đối soát của "Đơn vị vận chuyển A"
  (đơn vị giả định, bố cục cột tự đặt, không theo hãng thật nào).
Dữ liệu tổng hợp với seed cố định, không lấy từ cửa hàng hay hãng thật.
"""
import csv
import random
from datetime import date, timedelta

from openpyxl import Workbook

random.seed(3711)
NOI_NHAN = ["Hà Nội", "Hải Phòng", "Huế", "Đà Nẵng", "Quy Nhơn",
            "Nha Trang", "Đà Lạt", "Vũng Tàu", "Cần Thơ", "Bắc Ninh"]


def vnd(so):
    """30000 -> '30.000' (kiểu viết tiền trong file xuất ra)."""
    return f"{so:,}".replace(",", ".")


# 1) Đơn hàng của cửa hàng
don = []
for i in range(120):
    ngay = date(2026, 11, 1) + timedelta(days=i // 8)
    don.append({"Mã đơn": f"DH-{1001 + i}", "Ngày gửi": ngay,
                "Nơi nhận": random.choice(NOI_NHAN),
                "Tiền COD": random.randint(89, 1450) * 1000})

wb = Workbook()
ws = wb.active
ws.title = "Đơn hàng"
ws.append(list(don[0]))
for d in don:
    ws.append(list(d.values()))
for o in ws["B"][1:]:
    o.number_format = "DD/MM/YYYY"
for o in ws["D"][1:]:
    o.number_format = "#,##0"
wb.save("don_hang.xlsx")

# 2) Bảng kê của Đơn vị vận chuyển A, có cài sẵn các tình huống hay gặp
chi_so = list(range(120))
random.shuffle(chi_so)
thieu_bang_ke = set(chi_so[:9])        # chưa có trong bảng kê kỳ này
hoan = set(chi_so[9:19])               # hoàn hàng: thu 0 đồng, vẫn mất phí
mot_phan = set(chi_so[19:23])          # khách chỉ nhận một phần

dong = []
for i, d in enumerate(don):
    if i in thieu_bang_ke:
        continue
    phi = random.choice([18_000, 22_000, 25_000, 30_000, 35_000])
    phi_hoan, trang_thai, thu = 0, "Đã giao", d["Tiền COD"]
    if i in hoan:
        trang_thai, thu, phi_hoan = "Hoàn hàng", 0, phi // 2
    elif i in mot_phan:
        trang_thai = "Giao một phần"
        thu = int(round(d["Tiền COD"] * random.uniform(0.4, 0.7), -3))
    ma = d["Mã đơn"]
    kieu = random.random()             # cách ghi mã lộn xộn khi nhập tay
    if kieu < 0.12:
        ma = ma.lower()
    elif kieu < 0.22:
        ma = ma.replace("-", "")
    elif kieu < 0.30:
        ma = f" {ma} "
    elif kieu < 0.36:
        ma = ma.replace("-", " ")
    dong.append([f"A26{random.randint(10**6, 10**7 - 1)}", ma,
                 (d["Ngày gửi"] + timedelta(days=random.randint(1, 3))),
                 trang_thai, thu, phi, phi_hoan])

# Mã lạ: một mã gõ nhầm chữ O thay số 0, hai mã không có trong sổ cửa hàng
for ma, thu in [("DH-1O17", 455_000), ("DH-2045", 310_000),
                ("DH-0988", 0)]:
    phi = random.choice([22_000, 25_000])
    dong.append([f"A26{random.randint(10**6, 10**7 - 1)}", ma,
                 date(2026, 11, 12), "Hoàn hàng" if thu == 0 else "Đã giao",
                 thu, phi, phi // 2 if thu == 0 else 0])

dong.sort(key=lambda r: r[2])
# Một dòng hoàn hàng bị lặp lại: phí bị trừ hai lần
lap = next(r for r in dong if r[3] == "Hoàn hàng" and r[1].startswith("DH"))
dong.insert(dong.index(lap) + 1, list(lap))

with open("doi_soat_dvvc_a.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["Mã vận đơn", "Mã đơn shop", "Ngày giao", "Trạng thái",
                "Tiền thu hộ", "Phí vận chuyển", "Phí hoàn", "Thực trả"])
    for vd, ma, ngay, tt, thu, phi, ph in dong:
        w.writerow([vd, ma, f"{ngay:%d/%m/%Y}", tt, vnd(thu), vnd(phi),
                    vnd(ph), vnd(thu - phi - ph)])

print(f"Đã tạo don_hang.xlsx: {len(don)} đơn COD, gửi từ 01/11 đến 15/11/2026")
print(f"Đã tạo doi_soat_dvvc_a.csv: {len(dong)} dòng của Đơn vị vận chuyển A")
print("Dữ liệu tổng hợp, seed cố định. 6 dòng đầu của bảng kê (giá trị thô):")
with open("doi_soat_dvvc_a.csv", encoding="utf-8-sig") as f:
    for r in list(csv.reader(f))[1:7]:
        print(f"{r[1]!r:<12} {r[3]:<14} thu {r[4]:>9}  phí {r[5]:>6}  "
              f"trả {r[7]:>9}")
