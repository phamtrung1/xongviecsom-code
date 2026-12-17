"""Tạo dữ liệu mẫu TỔNG HỢP (seed cố định) cho một công ty giả định:
- don_hang_T11.csv: đơn hàng xuất từ phần mềm bán hàng, 01/11 đến 03/12/2026
- nhan_vien.csv: danh sách nhân viên kinh doanh
Cố ý cài sẵn 5 kiểu dữ liệu "khó" hay gặp ngoài đời."""
import csv
import random
from datetime import date, timedelta

random.seed(1164)
NGUONG = 150_000_000

CHI_NHANH = ["Hà Nội", "Hải Phòng", "Đà Nẵng", "Cần Thơ"]
HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi"]
DEM = ["Văn", "Thị", "Minh", "Thu", "Quốc", "Ngọc", "Hữu", "Thanh"]
TEN = ["An", "Bình", "Châu", "Dũng", "Giang", "Hạnh", "Khoa", "Lan",
       "Mạnh", "Nga", "Phúc", "Quyên", "Sơn", "Trang", "Uyên", "Vinh"]

nhan_vien = []
for i in range(16):
    nhan_vien.append({"Mã NV": f"NV{i + 1:02d}",
                      "Họ tên": f"{random.choice(HO)} {random.choice(DEM)} {TEN[i]}",
                      "Chi nhánh": CHI_NHANH[i // 4],
                      "hệ số": random.uniform(0.55, 1.45)})

don = []
ngay = date(2026, 11, 1)
while ngay <= date(2026, 12, 3):
    so_don = random.randint(6, 9) if ngay.weekday() == 6 else random.randint(13, 19)
    for _ in range(so_don):
        nv = random.choices(nhan_vien, weights=[n["hệ số"] for n in nhan_vien])[0]
        tien = round(random.lognormvariate(15.0, 0.85), -4)
        tien = int(min(max(tien, 250_000), 38_000_000))
        don.append({"ngày": ngay, "nv": nv, "tiền": tien})
    ngay += timedelta(days=1)


def tong_t11(ma):
    return sum(d["tiền"] for d in don if d["nv"]["Mã NV"] == ma and d["ngày"].month == 11)


# Một người đạt ĐÚNG ngưỡng thưởng: chỉnh đơn lớn nhất của người gần ngưỡng nhất
tong = {n["Mã NV"]: tong_t11(n["Mã NV"]) for n in nhan_vien}
ma_bien = min(tong, key=lambda m: abs(tong[m] - NGUONG))
don_lon = max((d for d in don if d["nv"]["Mã NV"] == ma_bien and d["ngày"].month == 11),
              key=lambda d: d["tiền"])
don_lon["tiền"] += NGUONG - tong[ma_bien]
assert 250_000 <= don_lon["tiền"] <= 45_000_000
tong[ma_bien] = tong_t11(ma_bien)

# Một người bị nhập 2 lần trong danh sách nhân viên (thử việc → chính thức)
ma_trung = min((m for m in tong if m != ma_bien), key=lambda m: abs(tong[m] - 100_000_000))

dem = {"chấm": 0, "chấm nhỏ": 0, "hà nội": 0, "Cần thơ": 0, "Đà Nẵng ": 0}
with open("don_hang_T11.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Mã đơn", "Ngày", "Chi nhánh", "Mã NV", "Số tiền"])
    for i, d in enumerate(don, 1):
        cn, tien = d["nv"]["Chi nhánh"], str(d["tiền"])
        r = random.random()
        if cn == "Hà Nội" and r < 0.06:
            cn = "hà nội"
        elif cn == "Cần Thơ" and r < 0.06:
            cn = "Cần thơ"
        elif cn == "Đà Nẵng" and r < 0.08:
            cn = "Đà Nẵng "                       # dấu cách thừa ở cuối
        dem[cn] = dem.get(cn, 0) + 1
        if random.random() < 0.07:                 # nhập tay, có dấu chấm
            tien = f"{d['tiền']:,}".replace(",", ".")
            dem["chấm"] += 1
            dem["chấm nhỏ"] += d["tiền"] < 1_000_000
        w.writerow([f"DH{i:05d}", d["ngày"].strftime("%d/%m/%Y"), cn,
                    d["nv"]["Mã NV"], tien])

with open("nhan_vien.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Mã NV", "Họ tên", "Loại HĐ"])
    for n in nhan_vien:
        if n["Mã NV"] == ma_trung:
            w.writerow([n["Mã NV"], n["Họ tên"], "Thử việc"])
        w.writerow([n["Mã NV"], n["Họ tên"], "Chính thức"])

so_t11 = sum(d["ngày"].month == 11 for d in don)
print(f"Đã tạo don_hang_T11.csv: {len(don)} đơn, 01/11 đến 03/12/2026")
print(f"  trong đó tháng 11: {so_t11} đơn, tháng 12: {len(don) - so_t11} đơn")
print(f"  tổng tiền tháng 11: {sum(d['tiền'] for d in don if d['ngày'].month == 11):,} đồng"
      .replace(",", "."))
print(f"Đã tạo nhan_vien.csv: {len(nhan_vien)} nhân viên, 4 chi nhánh")
print("Dữ liệu khó cài sẵn:")
print(f"  1. {dem['chấm']} ô số tiền nhập tay có dấu chấm, "
      f"{dem['chấm nhỏ']} ô dưới 1 triệu")
print("  2. Ngày dạng dd/mm/yyyy, dòng đầu tiên là 01/11/2026")
print(f"  3. Chi nhánh viết lệch: 'hà nội' {dem['hà nội']}, 'Cần thơ' "
      f"{dem['Cần thơ']}, 'Đà Nẵng ' {dem['Đà Nẵng ']} dòng")
print(f"  4. {ma_bien} có doanh số tháng 11 đúng bằng ngưỡng: "
      f"{tong[ma_bien]:,} đồng".replace(",", "."))
print(f"  5. {ma_trung} bị nhập 2 dòng trong danh sách nhân viên")
