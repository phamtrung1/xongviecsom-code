"""Tạo dữ liệu tổng hợp: nhan_vien.xlsx (60 dòng, seed cố định) và dap_an.csv."""
import csv
import random
import unicodedata
from collections import Counter

from openpyxl import Workbook

rng = random.Random(79)
HO = ["Nguyễn"] * 8 + ["Trần"] * 5 + ["Lê"] * 4 + ["Phạm"] * 3 + [
    "Hoàng", "Vũ", "Đặng", "Bùi", "Huỳnh", "Võ", "Phan", "Đỗ", "Hồ", "Ngô", "Lý"]
DEM = {"nam": ["Văn", "Đức", "Minh", "Quốc", "Hữu", "Thanh", "Gia", "Công"],
       "nữ": ["Thị", "Ngọc", "Thu", "Kim", "Bảo", "Mỹ", "Phương", "Hồng"]}
TEN = {"nam": ["An", "Bình", "Cường", "Dũng", "Hải", "Hiếu", "Khánh", "Long",
               "Nam", "Quân", "Sơn", "Thành", "Tuấn", "Việt", "Đạt"],
       "nữ": ["Anh", "Châu", "Chi", "Giang", "Hà", "Hoa", "Hương", "Lan",
              "Linh", "Mai", "Ngân", "Nhung", "Thảo", "Thư", "Trang", "Vy"]}
CHI_NHANH = ["Hà Nội", "Đà Nẵng", "TP.HCM", "Cần Thơ"]

# (họ, tên đệm, tên, cần xem lại?) — "đáp án" do bộ tạo dữ liệu biết trước
dong = []
for _ in range(51):
    gt = rng.choice(["nam", "nữ"])
    so_dem = rng.choices([0, 1, 2, 3], weights=[10, 55, 32, 3])[0]
    dem = " ".join(rng.sample(DEM[gt], so_dem))
    dong.append((rng.choice(HO), dem, rng.choice(TEN[gt]), False))
dong += [("Âu Dương", "Thị", "Lan", False), ("Tôn Thất", "Minh", "Quân", False),
         ("Tôn Nữ", "Thu", "Hà", False), ("Tôn Nữ", "Bảo", "Châu", False),
         ("Võ", "Thị Kim Ngọc", "Diệp", False),     # tên 5 chữ
         ("Lý", "", "Thảo", False)]                 # tên 2 chữ
dong += [("", "", "", True)] * 3        # ô trống, một chữ, có số: sửa ở bước sau
rng.shuffle(dong)

goc = []                                 # nội dung thô trong ô Họ và tên
for ho, dem, ten, _ in dong:
    goc.append(" ".join(x for x in (ho, dem, ten) if x))
lap = iter(["", "Linh", "Phạm Quốc Bảo 2"])
goc = [next(lap) if x[3] else g for x, g in zip(dong, goc)]

# làm bẩn 25 ô có tên thật: 6 in hoa, 5 in thường, 6 dấu cách thừa, 5 Unicode tổ hợp, 3 dấu cách cứng
sach = [i for i, x in enumerate(dong) if not x[3]]
chon = rng.sample(sach, 25)
loai = ["hoa"] * 6 + ["thuong"] * 5 + ["cach"] * 6 + ["nfd"] * 5 + ["cung"] * 3
dem_loai = Counter(loai)
for i, kieu in zip(chon, loai):
    s = goc[i]
    if kieu == "hoa":
        s = s.upper()
    elif kieu == "thuong":
        s = s.lower()
    elif kieu == "cach":
        s = ["  " + s, s + " ", s.replace(" ", "  ", 1)][rng.randrange(3)]
    elif kieu == "nfd":
        s = unicodedata.normalize("NFD", s)
    else:
        s = s.replace(" ", " ")
    goc[i] = s

wb = Workbook()
ws = wb.active
ws.title = "Nhân sự"
ws.append(["Mã NV", "Họ và tên", "Chi nhánh"])
with open("dap_an.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Mã NV", "Họ", "Tên đệm", "Tên", "Cần xem lại"])
    for n, ((ho, dem, ten, xem), g) in enumerate(zip(dong, goc), 1):
        ma = f"NV-{n:03d}"
        ws.append([ma, g, rng.choice(CHI_NHANH)])
        w.writerow([ma, ho, dem, ten, int(xem)])
wb.save("nhan_vien.xlsx")

so_chu = Counter(len(f"{a} {b} {c}".split()) for a, b, c, xem in dong if not xem)
print(f"Đã tạo nhan_vien.xlsx: {len(dong)} dòng (seed 79), đáp án trong dap_an.csv")
print("Số chữ trong họ tên:", " · ".join(f"{k} chữ: {v}" for k, v in sorted(so_chu.items())))
print("Ô bẩn:", ", ".join(f"{k} {v}" for k, v in [
    ("in hoa", dem_loai["hoa"]), ("in thường", dem_loai["thuong"]),
    ("dấu cách thừa", dem_loai["cach"]), ("Unicode tổ hợp", dem_loai["nfd"]),
    ("dấu cách cứng", dem_loai["cung"])]))
print("Họ kép (Âu Dương, Tôn Thất, Tôn Nữ):", sum(1 for x in dong if " " in x[0]), "dòng")
print("Dòng lạ: 1 ô trống, 1 ô một chữ, 1 ô có số")
print("Ba ô bẩn đầu tiên (repr):", *[repr(goc[i]) for i in chon[:3]], sep="\n  ")
