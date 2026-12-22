"""Tạo dữ liệu bán hàng giả lập của một công ty phân phối thiết bị văn phòng
giả định: mỗi tháng một file CSV, giống file phần mềm bán hàng xuất ra.
Tên người, mã khách đều là giả. Seed cố định nên chạy lại ra y hệt."""
import calendar
import csv
import random
from datetime import date
from pathlib import Path

R = random.Random(54)
NAM = 2026
NV = ["Nguyễn Minh Anh", "Trần Quốc Bảo", "Lê Thu Hà", "Phạm Đức Long",
      "Võ Ngọc Mai"]
NV_MOI, THANG_VAO = "Đỗ Gia Huy", 11          # nhân viên mới từ tháng 11
NHOM = {"Máy in": (4_500_000, 16_000_000, 1), "Mực in": (500_000, 3_500_000, 3),
        "Giấy": (700_000, 5_000_000, 4), "Văn phòng phẩm": (300_000, 2_000_000, 3)}
MUA_VU = [1.05, 0.70, 0.95, 1.00, 1.00, 0.95, 0.90, 1.00, 1.10, 1.10, 1.20, 1.25]
NGAY_XUAT = date(2026, 12, 16)                 # file tháng 12 mới đến 16/12

ra = Path("du_lieu")
ra.mkdir(exist_ok=True)
print("Dữ liệu giả lập: mỗi tháng một file xuất từ phần mềm bán hàng")
tong = huy_tong = 0
for m in range(1, 13):
    cuoi = calendar.monthrange(NAM, m)[1] if m < 12 else NGAY_XUAT.day
    ngay_lam = [date(NAM, m, d) for d in range(1, cuoi + 1)
                if date(NAM, m, d).weekday() < 6]          # thứ Hai – thứ Bảy
    nguoi = NV + ([NV_MOI] if m >= THANG_VAO else [])
    don = []
    for nv in nguoi:
        he_so = MUA_VU[m - 1] * (0.45 if nv == NV_MOI else 1)
        for _ in range(round(R.gauss(30, 4) * he_so * len(ngay_lam) / 26)):
            nhom = R.choices(list(NHOM), [v[2] for v in NHOM.values()])[0]
            lo, hi, _ = NHOM[nhom]
            don.append([R.choice(ngay_lam), nv, f"KH{R.randint(1, 140):03d}",
                        nhom, int(round(R.uniform(lo, hi), -3)),
                        "Đã hủy" if R.random() < 0.04 else "Hoàn thành"])
    don.sort(key=lambda d: d[0])
    ten = ra / f"don_hang_{NAM}-{m:02d}.csv"
    with open(ten, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Ngày", "Mã đơn", "Nhân viên", "Khách hàng", "Nhóm hàng",
                    "Thành tiền", "Trạng thái"])
        for i, (d, nv, kh, nhom, tien, tt) in enumerate(don, 1):
            w.writerow([d.strftime("%d/%m/%Y"), f"DH{m:02d}{i:04d}", nv, kh,
                        nhom, tien, tt])
    huy = sum(d[5] == "Đã hủy" for d in don)
    tong, huy_tong = tong + len(don), huy_tong + huy
    print(f"  {ten.name:<24}{len(don):>4} đơn ({huy} hủy)  "
          f"{don[0][0]:%d/%m} → {don[-1][0]:%d/%m}  {len(nguoi)} nhân viên")
so_don = f"{tong:,}".replace(",", ".")            # 1792 -> "1.792"
print(f"Tổng cộng 12 file, {so_don} đơn, {huy_tong} đơn hủy")
print(f"Từ tháng {THANG_VAO}: thêm nhân viên mới {NV_MOI}")
print(f"File tháng 12 mới xuất đến ngày {NGAY_XUAT:%d/%m/%Y} (tháng chưa hết)")
