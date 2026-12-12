"""Tạo phieu_chi.xlsx gồm 20 phiếu chi giả định.

Dữ liệu tổng hợp với seed cố định, không lấy từ người hay công ty thật.
"""
import random
from datetime import date, timedelta

from openpyxl import Workbook

random.seed(2611)
HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng",
      "Vũ", "Đặng", "Bùi", "Đỗ", "Ngô"]
DEM = ["Văn", "Thị", "Minh", "Thu", "Đức", "Ngọc", "Quang", "Thanh"]
TEN = ["An", "Bình", "Châu", "Dũng", "Giang", "Hà", "Khánh", "Linh",
       "Nam", "Phương", "Quân", "Trang", "Tuấn", "Yến"]
LY_DO = {
    "Hành chính": ["Mua văn phòng phẩm", "Mua nước uống", "Sửa máy in"],
    "Kinh doanh": ["Tiếp khách đối tác", "Công tác phí Đà Nẵng", "In tờ rơi"],
    "Kho vận": ["Phí giao hàng nội thành", "Thuê xe nâng", "Mua pallet gỗ"],
    "Nhân sự": ["Quà sinh nhật nhân viên", "Phí đăng tin tuyển dụng"],
}

wb = Workbook()
ws = wb.active
ws.title = "Phiếu chi"
ws.append(["Số phiếu", "Ngày", "Người nhận", "Bộ phận", "Lý do chi",
           "Số tiền"])
ngay = date(2026, 11, 2)
for i in range(1, 21):
    ngay += timedelta(days=random.choice([0, 1, 1, 2]))
    bo_phan = random.choice(list(LY_DO))
    ten = f"{random.choice(HO)} {random.choice(DEM)} {random.choice(TEN)}"
    so_tien = random.randint(25, 12_500) * 1_000
    ws.append([f"PC-{i:03d}", ngay, ten, bo_phan,
               random.choice(LY_DO[bo_phan]), so_tien])

# Ba ô cài sẵn để video có ví dụ cụ thể và "bẫy" thường gặp
ws["F2"] = 1_250_000                         # PC-001: ví dụ trong video
ws["F10"] = "2.400.000"                      # PC-009: số bị lưu dạng chữ
ws["E15"] = "Tiền điện, chia đều 3 bộ phận"
ws["F15"] = round(2_150_000 / 3, 2)          # PC-014: chia 3 nên có phần lẻ
for dong in ws.iter_rows(min_row=2):
    dong[1].number_format = "DD/MM/YYYY"
    dong[5].number_format = "#,##0"          # Excel sẽ hiện như số tròn
wb.save("phieu_chi.xlsx")
print(f"Đã tạo phieu_chi.xlsx: {ws.max_row - 1} phiếu chi giả định")
print("Giá trị thật trong ô (3 dòng đầu và 2 ô cài sẵn):")
for r in [2, 3, 4, 10, 15]:
    so, ngay, ten, _, ly_do, tien = [o.value for o in ws[r]]
    print(f"{so} {ngay:%d/%m/%Y} {ten:<18} {ly_do:<29} {tien!r:>11}")
