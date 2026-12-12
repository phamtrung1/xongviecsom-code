"""Tạo file chi phí chung GIẢ LẬP: một tổng tiền cần chia cho 12 chi nhánh
theo diện tích mặt bằng. Công ty và số liệu đều là giả định, seed cố định 3.

Lưu ý: mình cố ý chọn lô ngẫu nhiên đầu tiên mà cách làm tròn từng dòng lệch
từ 3 đồng trở lên, để có ví dụ minh họa. Ở lô khác, tổng có thể khớp hoặc
lệch ít hơn (thống kê ở thong_ke_lech.py)."""
import random
from fractions import Fraction

from openpyxl import Workbook

from phan_bo import lam_tron, vn

rd = random.Random(3)
TEN = ["Hà Nội", "Hải Phòng", "Vinh", "Huế", "Đà Nẵng", "Quy Nhơn",
       "Nha Trang", "Đà Lạt", "Biên Hòa", "TP.HCM", "Cần Thơ", "Cà Mau"]
while True:
    TONG = rd.randint(60_000_000, 90_000_000)          # đồng, số nguyên
    DIEN_TICH = [round(rd.uniform(40, 220) * 2) / 2 for _ in TEN]   # bội 0,5
    w = [Fraction(str(x)) for x in DIEN_TICH]
    tron = sum(lam_tron(Fraction(TONG) * x / sum(w)) for x in w)
    if abs(tron - TONG) >= 3:
        break

wb = Workbook()
ws = wb.active
ws.title = "Đơn vị"
ws.append(["Mã đơn vị", "Đơn vị", "Diện tích (m2)"])
for i, (ten, dt) in enumerate(zip(TEN, DIEN_TICH), 1):
    ws.append([f"CN{i:02d}", f"Chi nhánh {ten}", dt])
ws2 = wb.create_sheet("Tổng")
ws2.append(["Khoản mục", "Số tiền (đồng)"])
ws2.append(["Chi phí chung tháng 11/2026", TONG])
wb.save("chi_phi_chung.xlsx")

print("Đã tạo chi_phi_chung.xlsx (dữ liệu giả lập, seed 3)")
print(f"  Số đơn vị      : {len(DIEN_TICH)}")
print(f"  Tổng cần chia  : {vn(TONG)} đồng")
print(f"  Tổng diện tích : {sum(DIEN_TICH):g} m2".replace(".", ","))
print(f"  Nhỏ nhất / lớn nhất: {min(DIEN_TICH):g} / {max(DIEN_TICH):g} m2"
      .replace(".", ","))
