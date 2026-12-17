"""Tạo bảng thưởng quý giả lập (dữ liệu tổng hợp, seed cố định)."""
import csv
import random
from pathlib import Path

from cong_thuc import COT

SEED = 67
random.seed(SEED)

HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi", "Đỗ",
      "Hồ", "Ngô", "Dương", "Lý", "Phan", "Trịnh", "Mai"]
DEM = ["Văn", "Thị", "Minh", "Thu", "Quốc", "Ngọc", "Hữu", "Thanh", "Đức"]
TEN = ["An", "Bình", "Châu", "Dũng", "Giang", "Hà", "Hiếu", "Khánh", "Lan",
       "Long", "My", "Nam", "Nhung", "Phúc", "Quân", "Sơn", "Thảo", "Trang",
       "Tú", "Vy", "Yến", "Hải", "Linh", "Toàn"]
BO_PHAN = ["KD Hà Nội", "KD Đà Nẵng", "KD TP.HCM", "KD Cần Thơ"]
CHI_TIEU = [300, 400, 500, 600, 800]  # triệu đồng / quý

dong = []
for i in range(1, 181):
    ct = random.choice(CHI_TIEU) * 1_000_000
    # tỷ lệ hoàn thành chỉ tiêu: phần lớn quanh 70%–130%
    tl = random.choice([random.uniform(0.55, 0.95), random.uniform(0.8, 1.15),
                        random.uniform(1.0, 1.45)])
    ds = round(ct * tl / 100_000) * 100_000  # doanh số làm tròn 100 nghìn
    nghi = 0 if random.random() < 0.7 else random.randint(1, 3)
    tn = random.choice([0, 1, 1, 2, 2, 3, 3, 3, 4, 5, 6, 8])
    ten = f"{random.choice(HO)} {random.choice(DEM)} {random.choice(TEN)}"
    dong.append([f"NV{i:03d}", ten, random.choice(BO_PHAN), ds, ct, nghi, tn])

# 3 dòng nhân viên đã nghỉ việc: mã để trống, số liệu bỏ trống
for vi_tri in (41, 97, 150):
    dong.insert(vi_tri, ["", "(đã nghỉ việc)", "", "", "", "", ""])

Path("du_lieu").mkdir(exist_ok=True)
duong_dan = Path("du_lieu/thuong_quy3_2026.csv")
with open(duong_dan, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(list(COT.values()))
    w.writerows(dong)

co_ma = [d for d in dong if d[0]]
dat_120 = sum(d[3] >= d[4] * 1.2 for d in co_ma)
print(f"Đã tạo {duong_dan} (seed {SEED})")
print(f"Số dòng: {len(dong)} ({len(co_ma)} nhân viên, "
      f"{len(dong) - len(co_ma)} dòng mã trống)")
print(f"Đạt từ 120% chỉ tiêu: {dat_120} người, trong đó có nghỉ không phép: "
      f"{sum(d[3] >= d[4] * 1.2 and d[5] > 0 for d in co_ma)}")
print(f"Thâm niên đúng 3 năm: {sum(d[6] == 3 for d in co_ma)} người")
print("Dữ liệu tổng hợp, tên người là tên giả.")
