"""Tạo dữ liệu mẫu TỔNG HỢP (seed cố định): sổ theo dõi tạm ứng và các lần
hoàn ứng của một công ty giả định. Có cài sẵn các tình huống hay gặp ngoài đời
để kiểm tra script: hoàn ứng một phần, hoàn chia nhiều lần, hạn riêng do giám
đốc duyệt, hoàn vượt số tạm ứng, số tiền gõ bằng chữ, mã gõ sai hoa thường."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(65)
NGAY_BAO_CAO = date(2026, 12, 15)
Path("du_lieu").mkdir(exist_ok=True)

PHONG = ["Kinh doanh", "Kế toán", "Hành chính", "Kỹ thuật", "Kho vận",
         "Marketing"]
HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi", "Đỗ",
      "Hồ", "Ngô", "Dương"]
DEM = ["Văn", "Thị", "Minh", "Thu", "Quốc", "Ngọc", "Hữu", "Thanh"]
TEN = ["An", "Bình", "Chi", "Dũng", "Giang", "Hà", "Hải", "Khoa", "Lan",
       "Long", "Mai", "Nam", "Phúc", "Quân", "Tâm", "Thảo", "Trang", "Vy"]
NOI_DUNG = ["Công tác phí", "Mua văn phòng phẩm", "Tiếp khách",
            "Chi phí hội chợ", "Sửa chữa thiết bị", "Mua vật tư"]

nhan_vien = []
for i in range(36):
    ten = f"{random.choice(HO)} {random.choice(DEM)} {random.choice(TEN)}"
    nhan_vien.append((f"NV{101 + i:03d}", ten, PHONG[i % len(PHONG)]))

d = lambda x: x.strftime("%d/%m/%Y")
tien = lambda x: f"{x:,}".replace(",", ".")
dau = date(2026, 9, 1)
tam_ung, hoan_ung = [], []
dem = {"đủ 1 lần": 0, "chia 2 lần": 0, "một phần": 0, "chưa hoàn": 0,
       "hạn riêng": 0}
for i in range(240):
    ma = f"TU-{1001 + i}"
    ngay = dau + timedelta(days=random.randint(0, 104))
    nv = random.choice(nhan_vien)
    so = random.randint(5, 200) * 100_000
    han = ""
    if random.random() < 0.15:
        han = d(ngay + timedelta(days=random.randint(45, 75)))
        dem["hạn riêng"] += 1
    tam_ung.append([ma, d(ngay), nv[0], nv[1], nv[2],
                    random.choice(NOI_DUNG), tien(so), han])
    con = (NGAY_BAO_CAO - ngay).days
    kieu = random.choices(["đủ 1 lần", "chia 2 lần", "một phần", "chưa hoàn"],
                          [45, 10, 15, 30])[0]
    if con < 8:                       # mới tạm ứng mấy hôm: chưa kịp hoàn
        kieu = "chưa hoàn"
    dem[kieu] += 1
    ngay_hu = lambda: d(ngay + timedelta(days=random.randint(3, min(con, 50))))
    if kieu == "đủ 1 lần":
        hoan_ung.append([ma, ngay_hu(), tien(so)])
    elif kieu == "chia 2 lần":
        a = random.randint(1, so // 100_000 - 1) * 100_000
        hoan_ung += [[ma, ngay_hu(), tien(a)], [ma, ngay_hu(), tien(so - a)]]
    elif kieu == "một phần":
        a = random.randint(1, so // 100_000 - 1) * 100_000
        hoan_ung.append([ma, ngay_hu(), tien(a)])

# Cài sẵn lỗi nhập liệu hay gặp
cai = {}
for r, chu in zip(random.sample([r for r in tam_ung if r[0] not in
                                 {h[0] for h in hoan_ung}], 3),
                  ["3,5 triệu", "2tr", "khoảng 4 triệu"]):
    r[6] = chu                                  # số tiền gõ bằng chữ
cai["số tiền gõ bằng chữ"] = 3
so_tu = {r[0]: r[6] for r in tam_ung}
du = [h for h in hoan_ung if h[2] == so_tu[h[0]]]     # hoàn đủ một lần
chon = random.sample(du, 8)
for h in chon[:2]:                              # hoàn vượt số tạm ứng
    h[2] = tien(int(h[2].replace(".", "")) + 500_000)
cai["hoàn vượt số tạm ứng"] = 2
for h in chon[2:]:                              # mã gõ khác kiểu
    h[0] = random.choice([h[0].lower(), " " + h[0], h[0] + " "])
cai["mã TU gõ khác (thường, dấu cách)"] = 6
hoan_ung += [["TU-0987", "12/11/2026", "1.200.000"],
             ["TU-2050", "03/12/2026", "800.000"]]
cai["hoàn ứng có mã TU lạ"] = 2
hoan_ung.sort(key=lambda h: (h[1][6:], h[1][3:5], h[1][:2]))

COT_TU = ["Mã TU", "Ngày tạm ứng", "Mã NV", "Họ tên", "Phòng", "Nội dung",
          "Số tiền", "Hạn hoàn ứng"]
COT_HU = ["Mã TU", "Ngày hoàn ứng", "Số tiền hoàn"]
for ten, cot, dong in [("tam_ung.csv", COT_TU, tam_ung),
                       ("hoan_ung.csv", COT_HU, hoan_ung)]:
    with open(f"du_lieu/{ten}", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([cot] + dong)

# Bản "tháng sau" bị đổi tên một cột, dùng để thử lỗi hay gặp
with open("du_lieu/tam_ung_thang_sau.csv", "w", newline="",
          encoding="utf-8") as f:
    csv.writer(f).writerows([[c if c != "Số tiền" else "Số tiền (VNĐ)"
                              for c in COT_TU]] + tam_ung)

print(f"Dữ liệu giả lập (seed 65), ngày báo cáo {d(NGAY_BAO_CAO)}")
print(f"  tam_ung.csv : {len(tam_ung)} khoản tạm ứng, {len(nhan_vien)} nhân viên,"
      f" {len(PHONG)} phòng")
print(f"  hoan_ung.csv: {len(hoan_ung)} lần hoàn ứng")
print("Phân bố: " + ", ".join(f"{k} {v}" for k, v in dem.items()))
print("Lỗi nhập liệu cài sẵn:")
for k, v in cai.items():
    print(f"  - {k}: {v}")
