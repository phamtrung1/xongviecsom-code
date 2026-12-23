"""Tạo file xuất đơn hàng GIẢ LẬP của shop gốm online "Gốm Mộc Lam".

Dữ liệu tổng hợp (tên, số điện thoại đều giả), seed cố định 2026, đơn từ
01/01/2025 đến 15/12/2026. Cố tình cài những lỗi hay gặp khi gộp file
xuất đơn hàng: số điện thoại ghi nhiều kiểu, đơn bị lặp do hai file xuất
chồng ngày, đơn hủy, hoàn hàng, đơn đang giao và đơn thiếu số điện thoại.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

rd = random.Random(2026)
DAU, CHOT = date(2025, 1, 1), date(2026, 12, 15)
SO_NGAY = (CHOT - DAU).days

HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ",
      "Đặng", "Bùi", "Đỗ", "Hồ", "Ngô", "Dương", "Lý", "Trịnh", "Mai"]
DEM_NU, DEM_NAM = ["Thị", "Ngọc", "Thu", "Minh", "Hồng"], ["Văn", "Minh",
                                                        "Quốc", "Đức"]
TEN_NU = ["Lan", "Hoa", "Mai", "Hương", "Trang", "Linh", "Thảo", "Vy", "Hà",
          "Yến", "Nhung", "Quyên", "Tâm", "Uyên", "Ngân", "Diệp"]
TEN_NAM = ["An", "Bình", "Cường", "Dũng", "Hải", "Khoa", "Long", "Nam",
           "Phúc", "Quân", "Sơn", "Tài", "Thắng", "Vinh"]
DAU_SO = ["090", "091", "093", "097", "098", "086", "088", "070", "076",
          "077", "079", "081", "083", "084", "032", "033", "035", "038"]


def ten_moi():
    if rd.random() < 0.7:
        return f"{rd.choice(HO)} {rd.choice(DEM_NU)} {rd.choice(TEN_NU)}"
    return f"{rd.choice(HO)} {rd.choice(DEM_NAM)} {rd.choice(TEN_NAM)}"


def viet_sdt(s, kieu):                     # cùng một số, 5 cách ghi
    return [s, f"{s[:4]} {s[4:7]} {s[7:]}", "+84" + s[1:], "84" + s[1:],
            f"{s[:4]}.{s[4:7]}.{s[7:]}"][kieu]


def ngay(d0, d1):                          # một ngày ngẫu nhiên trong đoạn
    return d0 + timedelta(days=rd.randint(0, max(0, (d1 - d0).days)))


def chuoi_don(bat_dau, ket_thuc, cach_tb):  # mua đều đặn cách nhau ~cach_tb
    d, ds = bat_dau, []
    while d <= ket_thuc:
        ds.append(d)
        d += timedelta(days=max(12, round(rd.gauss(cach_tb, cach_tb / 3))))
    return ds


# Kiểu khách (chỉ dùng để tạo dữ liệu, script phân nhóm KHÔNG biết cột này)
KIEU = ([("đều đặn", 70), ("bỏ đi", 90), ("thỉnh thoảng", 280),
         ("một lần", 470), ("mới", 90)])
khach, so_da_dung = [], set()
for kieu, n in KIEU:
    for _ in range(n):
        s = rd.choice(DAU_SO) + f"{rd.randint(0, 9_999_999):07d}"
        while s in so_da_dung:
            s = rd.choice(DAU_SO) + f"{rd.randint(0, 9_999_999):07d}"
        so_da_dung.add(s)
        if kieu == "đều đặn":
            ds = chuoi_don(ngay(DAU, date(2025, 6, 30)), CHOT,
                           rd.choice([35, 45, 55]))
        elif kieu == "bỏ đi":
            dung = CHOT - timedelta(days=rd.randint(130, 420))
            ds = chuoi_don(ngay(DAU, dung - timedelta(days=120)), dung,
                           rd.choice([30, 40, 50]))
        elif kieu == "thỉnh thoảng":
            ds = sorted(ngay(DAU, CHOT) for _ in range(rd.choice([2, 2, 3, 4])))
        elif kieu == "một lần":
            ds = [ngay(DAU, CHOT - timedelta(days=61))]
        else:
            d0 = ngay(CHOT - timedelta(days=58), CHOT - timedelta(days=6))
            ds = [d0] + ([ngay(d0 + timedelta(days=5), CHOT)]
                         if rd.random() < 0.25 else [])
        khach.append({"sdt": s, "ten": ten_moi(), "ngay": ds,
                      "gia": rd.lognormvariate(12.9 + (kieu in ("đều đặn",
                                                 "bỏ đi")) * 0.25, 0.45),
                      "kieu_sdt": rd.choice([0, 0, 0, 1, 2, 4]),
                      "lan_lon": rd.random() < 0.2})

don = []
for k in khach:
    for d in k["ngay"]:
        kieu = rd.choice([0, 1, 2, 3, 4]) if k["lan_lon"] else k["kieu_sdt"]
        ten = k["ten"]
        if k["lan_lon"] and rd.random() < 0.3:      # lúc ghi tên, lúc gọi tắt
            ten = ("Chị " if ten.split()[-1] in TEN_NU
                   else "Anh ") + ten.split()[-1]
        tien = max(95_000, round(k["gia"] * rd.uniform(0.6, 1.5) / 5000) * 5000)
        r = rd.random()
        tt = ("Đang giao" if (CHOT - d).days < 4 else "Đã hủy" if r < 0.06
              else "Hoàn hàng" if r < 0.09 else "Hoàn thành")
        don.append([d, viet_sdt(k["sdt"], kieu), ten, tien, tt,
                    rd.choice(["Website", "Zalo", "Fanpage", "Sàn TMĐT"])])

# 7 đơn khách mua tại quầy hội chợ, không để lại số điện thoại
for _ in range(7):
    don.append([ngay(DAU, CHOT), rd.choice(["", "không có"]), ten_moi(),
                rd.randint(30, 120) * 5000, "Hoàn thành", "Hội chợ"])

don.sort(key=lambda x: x[0])
for i, x in enumerate(don, 1):
    x.insert(0, f"GML{i:05d}")
# Gộp file tháng 6 và tháng 7: file tháng 6 lỡ xuất tới 05/07 nên lặp đơn
lap = [x for x in don if date(2026, 7, 1) <= x[1] <= date(2026, 7, 5)]
dong = don + lap
dong.sort(key=lambda x: (x[1], x[0]))

Path("du_lieu").mkdir(exist_ok=True)
with open("du_lieu/don_hang_2025_2026.csv", "w", newline="",
          encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Mã đơn", "Ngày đặt", "Số điện thoại", "Tên khách",
                "Tổng tiền", "Trạng thái", "Kênh"])
    for ma, d, sdt, ten, tien, tt, kenh in dong:
        w.writerow([ma, d.strftime("%d/%m/%Y"), sdt, ten,
                    f"{tien:,}".replace(",", "."), tt, kenh])

so = lambda x: f"{x:,}".replace(",", ".")
dem = lambda t: sum(x[5] == t for x in don)
print("Đã tạo du_lieu/don_hang_2025_2026.csv (shop giả lập Gốm Mộc Lam)")
print("(dữ liệu giả lập: tên, số điện thoại đều giả; seed 2026)")
print(f"{so(len(dong))} dòng đơn hàng, 01/01/2025 đến 15/12/2026, "
      f"{so(len(khach))} khách có số điện thoại")
print("Các vấn đề cài sẵn để kiểm tra script:")
print(f"  Đơn lặp do gộp 2 file chồng ngày : {len(lap)} dòng")
print(f"  Đơn đã hủy / hoàn hàng           : {dem('Đã hủy')} / "
      f"{dem('Hoàn hàng')}")
print(f"  Đơn đang giao (chưa xong)        : {dem('Đang giao')}")
print(f"  Khách ghi số điện thoại lẫn kiểu : "
      f"{sum(k['lan_lon'] and len(k['ngay']) > 1 for k in khach)} khách")
print("  Đơn không có số điện thoại       : 7 đơn")
