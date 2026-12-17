"""Tạo dữ liệu GIẢ LẬP cho một công ty giả định: file chỉ tiêu tháng 11/2026
(Excel) và file đơn hàng xuất từ phần mềm bán hàng (CSV), 32 nhân viên."""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

random.seed(2026)
Path("du_lieu").mkdir(exist_ok=True)

HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi", "Đỗ",
      "Hồ", "Ngô", "Dương", "Lý", "Phan", "Trịnh", "Mai"]
NAM = (["Văn", "Minh", "Quốc", "Đức", "Hữu"],
       ["An", "Bảo", "Cường", "Dũng", "Hải", "Khoa", "Lâm", "Nam", "Phúc",
        "Quân", "Sơn", "Thắng", "Toàn", "Vinh"])
NU = (["Thị", "Ngọc", "Thu", "Thanh", "Mỹ"],
      ["Anh", "Châu", "Diệp", "Hà", "Hằng", "Linh", "Loan", "Nhung",
       "Oanh", "Phương", "Quyên", "Trang", "Uyên", "Yến"])
CHI_NHANH = ["Hà Nội", "Đà Nẵng", "TP.HCM", "Cần Thơ"]

ten_da_dung, nhan_vien = set(), []
for i in range(1, 33):
    while True:
        dem, ten = NAM if random.random() < 0.5 else NU
        ho_ten = f"{random.choice(HO)} {random.choice(dem)} {random.choice(ten)}"
        if ho_ten not in ten_da_dung:
            ten_da_dung.add(ho_ten)
            break
    ds = random.randrange(30, 91) * 10_000_000          # 300–900 triệu
    kh = random.randrange(6, 19)
    he_so = min(max(random.gauss(0.92, 0.2), 0.45), 1.35)
    he_so_kh = min(max(random.gauss(he_so, 0.25), 0.2), 1.6)
    nhan_vien.append({"ma": f"NV{i:03d}", "ten": ho_ten,
                      "cn": CHI_NHANH[(i - 1) // 8], "ds": ds, "kh": kh,
                      "he_so": he_so, "he_so_kh": he_so_kh})

# Ba trường hợp đặc biệt cài sẵn
nv = {x["ma"]: x for x in nhan_vien}
nv["NV007"].update(he_so=0.62, he_so_kh=2.0)    # rất nhiều khách mới, ít doanh số
nv["NV019"].update(he_so=0.0, he_so_kh=0.0)     # không có đơn nào trong tháng
nv["NV032"].update(he_so=0.35, he_so_kh=0.5)    # vào làm 16/11, chưa giao chỉ tiêu

dau_thang, don = date(2026, 11, 1), []
dem_kh = 0


def ma_kh_moi():
    global dem_kh
    dem_kh += 1
    return f"KH{dem_kh:05d}"


khach_cu = [ma_kh_moi() for _ in range(400)]
for x in nhan_vien:
    muc = x["ds"] * x["he_so"]
    so_kh_moi = round(x["kh"] * x["he_so_kh"])
    tu_ngay = 15 if x["ma"] == "NV032" else 0
    tong, cac_don = 0, []
    while (con_lai := int(round(muc - tong, -4))) > 0:
        gia = min(random.randrange(200, 3001) * 10_000, con_lai)
        tong += gia
        cac_don.append(gia)
    for k, gia in enumerate(cac_don):
        moi = k < so_kh_moi
        don.append([x["ma"], ma_kh_moi() if moi else random.choice(khach_cu),
                    "Có" if moi else "Không", gia, "Hoàn thành", tu_ngay])
    for _ in range(round(len(cac_don) * random.uniform(0.04, 0.16))):
        trang_thai = random.choice(["Đã hủy", "Đã hủy", "Trả hàng"])
        moi = random.random() < 0.3
        don.append([x["ma"], ma_kh_moi() if moi else random.choice(khach_cu),
                    "Có" if moi else "Không",
                    random.randrange(200, 3001) * 10_000, trang_thai, tu_ngay])

for d in don:                                    # ngày trong tháng 11
    d[5] = dau_thang + timedelta(days=random.randrange(d[5], 30))
# Lỗi hay gặp 1: 4 đơn ngoài tháng lọt vào file xuất
for d in random.sample(don, 4):
    d[5] = random.choice([date(2026, 10, 31), date(2026, 12, 1)])
# Lỗi hay gặp 2: 3 đơn gõ nhầm mã nhân viên
for d in random.sample([d for d in don if d[0] == "NV032"], 3):
    d[0] = "NV320"
# Lỗi hay gặp 3: mã nhân viên viết thường, thừa dấu cách
sai_ma = random.sample(range(len(don)), 45)
for j, i in enumerate(sai_ma):
    m = don[i][0]
    don[i][0] = [m.lower(), f" {m}", f"{m[:2]} {m[2:]}"][j % 3]

don.sort(key=lambda d: (d[5], d[0].strip().upper()))
bang = pd.DataFrame([
    [f"DH{d[5]:%y%m}-{i:04d}", f"{d[5]:%d/%m/%Y}", d[0], d[1], d[2],
     f"{d[3]:,}".replace(",", "."), d[4]]
    for i, d in enumerate(don, 1)],
    columns=["Số đơn", "Ngày", "Mã NV", "Mã KH", "Khách mới", "Doanh thu",
             "Trạng thái"])
bang.to_csv("du_lieu/don_hang_T11_2026.csv", index=False, encoding="utf-8")

chi_tieu = pd.DataFrame([
    [x["ma"], x["ten"], x["cn"],
     None if x["ma"] == "NV032" else x["ds"],
     None if x["ma"] == "NV032" else x["kh"]] for x in nhan_vien],
    columns=["Mã NV", "Họ tên", "Chi nhánh", "Chỉ tiêu doanh số",
             "Chỉ tiêu KH mới"])
chi_tieu.to_excel("du_lieu/chi_tieu_T11_2026.xlsx", index=False)

tt = bang["Trạng thái"].value_counts()
print("Dữ liệu GIẢ LẬP (seed 2026), công ty giả định, tháng 11/2026")
print(f"  chi_tieu_T11_2026.xlsx : {len(chi_tieu)} nhân viên, "
      f"{len(CHI_NHANH)} chi nhánh")
print(f"  don_hang_T11_2026.csv  : {len(bang):,} đơn hàng".replace(",", "."))
xong = f"{tt['Hoàn thành']:,}".replace(",", ".")
print(f"    Hoàn thành {xong}, Đã hủy {tt['Đã hủy']}, "
      f"Trả hàng {tt['Trả hàng']}")
print("Lỗi cài sẵn để script phải xử lý:")
print(f"  {len(sai_ma)} dòng mã NV viết thường / thừa dấu cách")
print("  4 đơn ngày ngoài tháng 11, 3 đơn gõ nhầm mã NV320")
print("  NV019 không có đơn nào, NV032 vào làm giữa tháng chưa có chỉ tiêu")
