"""Tạo dữ liệu mẫu: bảng kê công tác phí tháng 11/2026 của một công ty giả định.
Dữ liệu tổng hợp, seed cố định. Cố ý cài vài lỗi nhập liệu hay gặp."""
import csv
import random
from pathlib import Path

random.seed(74)
TEN = ["Nguyễn Văn An", "Trần Thị Hoa", "Lê Minh Khoa", "Phạm Thu Trang",
       "Hoàng Quốc Bảo", "Vũ Ngọc Lan", "Đỗ Đức Thắng", "Bùi Thanh Hương",
       "Đặng Hải Nam", "Ngô Thị Mai"]
PHONG = ["Kinh doanh", "Kế toán", "Kỹ thuật", "Hành chính"]
KHOAN = [("Vé xe khách", 180, 650), ("Phòng nghỉ", 350, 900),
         ("Phụ cấp lưu trú", 150, 300), ("Taxi", 60, 320)]
NOI = ["Hải Phòng", "Đà Nẵng", "Cần Thơ", "Nha Trang", "Vinh"]
COT = ["Mã NV", "Họ tên", "Phòng ban", "Ngày", "Nơi đến", "Khoản chi",
       "Số tiền"]

nv = [(f"NV{101 + i}", ten, PHONG[i % 4]) for i, ten in enumerate(TEN)]
dong = []
for _ in range(40):
    ma, ten, phong = random.choice(nv)
    khoan, thap, cao = random.choice(KHOAN)
    tien = random.randint(thap, cao) * 1000
    ngay = f"{random.randint(2, 27):02d}/11/2026"
    dong.append([ma, ten, phong, ngay, random.choice(NOI), khoan,
                 f"{tien:,}".replace(",", ".")])
dong.sort(key=lambda d: (d[3][3:5], d[3][:2], d[0]))

# Ba lỗi nhập liệu cài sẵn (vị trí cố định): đơn vị "k", ô trống, chữ O
BAY = {8: "850k", 22: "", 30: "45O.000"}
for i, gia_tri in BAY.items():
    dong[i][6] = gia_tri

Path("du_lieu").mkdir(exist_ok=True)


def ghi(ten_file, tieu_de, encoding="utf-8"):
    with open(f"du_lieu/{ten_file}", "w", encoding=encoding, newline="") as f:
        w = csv.writer(f)
        w.writerow(tieu_de)
        w.writerows(dong)


ghi("cong_tac_phi_T11.csv", COT)
# Bản có người đổi tên cột "Số tiền" thành "Thành tiền"
ghi("cong_tac_phi_T11_doi_ten_cot.csv", COT[:-1] + ["Thành tiền"])
# Bản lưu theo bảng mã UTF-16 (kiểu "Unicode Text"), không phải UTF-8
ghi("cong_tac_phi_T11_utf16.csv", COT, encoding="utf-16")

print(f"Đã tạo {len(dong)} dòng công tác phí tháng 11/2026 (seed 74)")
print(f"  {len(nv)} nhân viên, {len(PHONG)} phòng ban, dữ liệu giả lập")
print("Lỗi nhập liệu cài sẵn ở cột Số tiền:")
for i, gia_tri in BAY.items():
    print(f"  dòng {i + 2} của file (mã {dong[i][0]}): {gia_tri!r}")
print("Thêm 2 bản lỗi của cả file:")
print("  cong_tac_phi_T11_doi_ten_cot.csv: cột Số tiền đổi thành Thành tiền")
print("  cong_tac_phi_T11_utf16.csv: lưu bảng mã UTF-16, không phải UTF-8")
