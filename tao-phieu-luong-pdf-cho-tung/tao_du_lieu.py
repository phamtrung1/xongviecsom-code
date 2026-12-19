"""Tạo bang_luong_T11_2026.xlsx gồm 24 nhân viên giả định.

Dữ liệu tổng hợp với seed cố định, không lấy từ người hay công ty thật.
Hai sheet: "Bảng lương" (số liệu) và "Mật khẩu" (mật khẩu từng người).
"""
import random

from openpyxl import Workbook

random.seed(2412)
HO = ["Lâm", "Tạ", "Cao", "Mai", "Kiều", "Đoàn", "Phan", "Hồ", "Trịnh", "Lưu"]
DEM = ["Quốc", "Thị", "Hải", "Kim", "Gia", "Bảo", "Xuân", "Anh"]
TEN = ["Bích", "Cường", "Diệp", "Hiếu", "Khoa", "Lan", "My", "Nhi",
       "Phúc", "Sơn", "Thảo", "Việt"]
PHONG = ["Kế toán", "Kho vận", "Kinh doanh", "Hành chính", "Sản xuất"]
TIEU_DE = ["Mã NV", "Họ tên", "Phòng ban", "Lương cơ bản", "Ngày công",
           "Phụ cấp", "Thưởng", "Giờ tăng ca", "Trích theo lương", "Tạm ứng"]

ten_da_dung = set()
dong = []
mat_khau = []
for i in range(1, 25):
    while True:
        ten = f"{random.choice(HO)} {random.choice(DEM)} {random.choice(TEN)}"
        if ten not in ten_da_dung:
            ten_da_dung.add(ten)
            break
    luong = random.randint(8, 22) * 500_000
    ngay_cong = random.choice([25, 25, 25, 24, 24, 23, 22])
    phu_cap = random.choice([600_000, 600_000, 900_000])
    thuong = random.choice([0, 0, 500_000, 1_000_000, 1_500_000])
    gio_tc = random.choice([0, 0, 2, 4, 6, 8, 10])
    trich = int(luong * 0.105 / 1000 + 0.5) * 1000
    tam_ung = random.choice([0, 0, 0, 500_000, 1_000_000, 2_000_000])
    dong.append([f"NV{i:03d}", ten, random.choice(PHONG), luong, ngay_cong,
                 phu_cap, thuong, gio_tc, trich, tam_ung])
    mat_khau.append([f"NV{i:03d}", f"{random.randint(100_000, 999_999)}"])

# Ba "bẫy" cài sẵn, hay gặp ngoài đời
dong[3][6] = None                       # NV004: ô Thưởng để trống
dong[8][3:5] = [5_000_000, 20]          # NV009: lương thấp, ngày công ít
dong[8][9] = 9_000_000                  # NV009: tạm ứng lớn hơn thu nhập
mat_khau[16][1] = 45123                 # NV017: mật khẩu 045123 bị Excel
                                        # đổi thành số, mất số 0 đầu

wb = Workbook()
ws = wb.active
ws.title = "Bảng lương"
ws.append(TIEU_DE)
for d in dong:
    ws.append(d)
for hang in ws.iter_rows(min_row=2, min_col=4):
    for o in hang:
        o.number_format = "#,##0"
ws2 = wb.create_sheet("Mật khẩu")
ws2.append(["Mã NV", "Mật khẩu PDF"])
for m in mat_khau:
    ws2.append(m)
wb.save("bang_luong_T11_2026.xlsx")

print(f"Đã tạo bang_luong_T11_2026.xlsx: {len(dong)} nhân viên giả định")
print(f"{len(set(d[2] for d in dong))} phòng ban, tháng 11/2026,"
      " ngày công chuẩn 25")
print("Giá trị thật trong ô (3 dòng đầu và 3 ô cài sẵn):")
for r in [2, 3, 4, 5, 10]:
    ma, ten, _, luong, ngay, _, thuong, *_ = [o.value for o in ws[r]]
    tien = f"{luong:,}".replace(",", ".")
    print(f"{ma} {ten:<16}{tien:>10} {ngay} công  thưởng {thuong!r}")
print(f"Sheet Mật khẩu: NV017 = {ws2['B18'].value!r} (kiểu "
      f"{type(ws2['B18'].value).__name__})")
