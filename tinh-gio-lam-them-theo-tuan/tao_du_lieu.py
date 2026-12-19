"""Tạo dữ liệu GIẢ LẬP: phiếu ghi nhận làm thêm giờ của 30 nhân viên
từ 26/10/2026 đến 30/11/2026, và giờ làm thêm lũy kế tháng 1 đến tháng 10."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(2026)
Path("du_lieu").mkdir(exist_ok=True)

HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đỗ", "Bùi", "Ngô", "Lý"]
DEM = ["Văn", "Thị", "Minh", "Thu", "Đức", "Ngọc", "Quang", "Thanh"]
TEN = ["An", "Bảo", "Chi", "Dũng", "Giang", "Hà", "Khánh", "Lan", "Nam",
       "Oanh", "Phúc", "Quân", "Sương", "Tâm", "Uyên", "Vinh", "Xuân", "Yến"]
PHONG = ["Kho vận", "Kỹ thuật", "Kinh doanh", "Kế toán"]
# kiểu làm thêm: (xác suất mỗi ngày thường, số giờ tối đa, xác suất thứ Bảy)
KIEU = {"ít": (0.12, 2.0, 0.08), "vừa": (0.30, 3.0, 0.30),
        "nhiều": (0.55, 3.5, 0.65)}
LUY_KE = {"ít": (20, 70), "vừa": (80, 130), "nhiều": (140, 178)}

ten_da_dung, nhan_vien = set(), []
for i in range(1, 31):
    while (ten := f"{random.choice(HO)} {random.choice(DEM)} "
                  f"{random.choice(TEN)}") in ten_da_dung:
        pass
    ten_da_dung.add(ten)
    kieu = "nhiều" if i % 8 == 3 else ("vừa" if i % 3 == 0 else "ít")
    nhan_vien.append((f"NV{i:03d}", ten, PHONG[i % 4], kieu))

hh = lambda phut: f"{phut // 60:02d}:{phut % 60:02d}"
phieu = []
ngay, cuoi = date(2026, 10, 26), date(2026, 11, 30)
while ngay <= cuoi:
    for ma, ten, phong, kieu in nhan_vien:
        p_thuong, toi_da, p_bay = KIEU[kieu]
        if ngay.weekday() < 5 and random.random() < p_thuong:
            dai = random.randrange(60, int(toi_da * 60) + 1, 30)
            phieu.append([ma, ten, phong, ngay, hh(1050), hh(1050 + dai)])
        elif ngay.weekday() == 5 and random.random() < p_bay:
            phieu.append([ma, ten, phong, ngay, "08:00", "12:00"])
            if kieu == "nhiều" and random.random() < 0.5:
                phieu.append([ma, ten, phong, ngay, "13:00", "17:00"])
    ngay += timedelta(days=1)

# Lỗi hay gặp ngoài đời, cài sẵn có chủ đích
nv = {x[0]: x for x in nhan_vien}
for ma, d, tu, den in [("NV011", 27, "20:00", "01:30"),    # kiểm kê qua đêm
                       ("NV019", 27, "20:00", "01:00")]:
    phieu.append([*nv[ma][:3], date(2026, 11, d), tu, den])
trung = random.sample(phieu, 7)                       # nhập trùng 2 lần
phieu += [list(x) for x in trung]
phieu.sort(key=lambda x: (x[3], x[0], x[4]))

with open("du_lieu/lam_them_26-10_30-11.csv", "w", newline="",
          encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["Mã NV", "Họ tên", "Phòng ban", "Ngày", "Từ giờ", "Đến giờ"])
    for x in phieu:
        w.writerow([*x[:3], x[3].strftime("%d/%m/%Y"), *x[4:]])

with open("du_lieu/luy_ke_T1_T10_2026.csv", "w", newline="",
          encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["Mã NV", "Giờ làm thêm T1-T10"])
    for ma, _, _, kieu in nhan_vien:
        w.writerow([ma, random.randrange(*LUY_KE[kieu])])

dem = {k: sum(x[3] == k for x in nhan_vien) for k in KIEU}
print(f"Nhân viên: {len(nhan_vien)} (ít làm thêm {dem['ít']}, vừa "
      f"{dem['vừa']}, nhiều {dem['nhiều']})")
print(f"Phiếu làm thêm 26/10 đến 30/11/2026: {len(phieu)} dòng")
print("Cài sẵn: 7 dòng nhập trùng, 2 ca làm thêm qua nửa đêm (27/11)")
print("Đã ghi: du_lieu/lam_them_26-10_30-11.csv")
print("        du_lieu/luy_ke_T1_T10_2026.csv (giờ làm thêm T1 đến T10)")
