"""Tạo dữ liệu mẫu TỔNG HỢP (số khởi tạo cố định) cho cửa hàng giả định:
danh sách cộng tác viên và file đơn hàng xuất từ phần mềm bán hàng."""
import csv
import os
import random
from datetime import datetime, timedelta

rng = random.Random(2026)
os.makedirs("du_lieu", exist_ok=True)

HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi", "Đỗ", "Võ"]
DEM = ["Văn", "Thị", "Minh", "Ngọc", "Quốc", "Thu", "Hữu", "Mai"]
TEN = ["An", "Bình", "Chi", "Dũng", "Giang", "Hà", "Khoa", "Lan", "Nam",
       "Phúc", "Quân", "Sơn", "Thảo", "Trang", "Vy", "Yến"]
KHU_VUC = ["Hà Nội", "TP. Hồ Chí Minh", "Đà Nẵng", "Cần Thơ", "Hải Phòng",
           "Nghệ An", "Đắk Lắk"]

# 1) Danh sách 30 cộng tác viên, tên giả, không trùng nhau
tat_ca = [f"{h} {d} {t}" for h in HO for d in DEM for t in TEN]
ten_ctv = rng.sample(tat_ca, 30)
ctv = [(f"CTV{i:03d}", ten_ctv[i - 1], rng.choice(KHU_VUC))
       for i in range(1, 31)]
with open("du_lieu/danh_sach_ctv.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["Mã CTV", "Họ tên", "Khu vực"])
    w.writerows(ctv)

# 2) Số đơn của mỗi người: 3 người bán rất mạnh, 5 người khá, còn lại ít
nhom = list(range(30))
rng.shuffle(nhom)
so_don = {}
for k, i in enumerate(nhom):
    if k < 3:
        so_don[ctv[i][0]] = rng.randint(125, 165)
    elif k < 8:
        so_don[ctv[i][0]] = rng.randint(55, 95)
    else:
        so_don[ctv[i][0]] = rng.randint(6, 50)

dau_thang = datetime(2026, 11, 1)


def ngay_ngau_nhien(lui_ngay=0):
    t = dau_thang + timedelta(days=rng.randint(0, 29), hours=rng.randint(7, 22),
                              minutes=rng.randint(0, 59))
    return t - timedelta(days=lui_ngay)


def tao_don(ma_ctv, ngay):
    tien = rng.randint(80, 1800) * 1000
    giam = rng.choice([0, 0, 0, 0.05, 0.1])
    giam_gia = int(tien * giam) // 1000 * 1000
    r = rng.random()
    tt = "Hoàn thành" if r < 0.90 else ("Đã hủy" if r < 0.95 else "Hoàn trả")
    return [None, ngay, ma_ctv, tien, giam_gia,
            rng.choice([0, 20_000, 25_000, 30_000, 35_000]), tt]


don = []
for ma, n in so_don.items():
    for _ in range(n):
        don.append(tao_don(ma, ngay_ngau_nhien()))
n_khong_ctv = 60                       # khách mua trực tiếp, không qua CTV
for _ in range(n_khong_ctv):
    don.append(tao_don("", ngay_ngau_nhien()))
n_ma_la = 3                            # gõ sai mã CTV
for _ in range(n_ma_la):
    don.append(tao_don("CTV099", ngay_ngau_nhien()))
n_thang_truoc = 4                      # đơn đặt cuối tháng trước
for _ in range(n_thang_truoc):
    d = tao_don(rng.choice(ctv)[0], dau_thang - timedelta(days=1, minutes=-rng.randint(0, 600)))
    don.append(d)

don.sort(key=lambda r: r[1])
for i, r in enumerate(don, 1):
    r[0] = f"DH{10000 + i}"

# 3) Xuất đơn bị lặp: 12 dòng bị ghi hai lần
n_lap = 12
chi_so = sorted(rng.sample(range(len(don)), n_lap), reverse=True)
for i in chi_so:
    don.insert(i + 1, list(don[i]))

FILE = "du_lieu/don_hang_T11_2026.csv"
with open(FILE, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["Mã đơn", "Ngày đặt", "Mã CTV", "Tiền hàng", "Giảm giá",
                "Phí vận chuyển", "Trạng thái"])
    for r in don:
        w.writerow([r[0], r[1].strftime("%d/%m/%Y %H:%M"), *r[2:]])

huy = sum(1 for r in don if r[6] == "Đã hủy")
hoan = sum(1 for r in don if r[6] == "Hoàn trả")
print("Đã tạo dữ liệu giả lập (số khởi tạo 2026):")
print(f"  {len(ctv)} cộng tác viên, {len(don)} dòng đơn hàng")
print(f"  {n_lap} dòng bị xuất lặp, {n_thang_truoc} đơn đặt cuối tháng 10")
print(f"  {n_khong_ctv} đơn không có mã CTV, {n_ma_la} đơn mã CTV lạ")
print(f"  Đơn đã hủy: {huy} dòng, hoàn trả: {hoan} dòng (đã gồm dòng lặp)")
print(f"Tệp: {FILE}")
