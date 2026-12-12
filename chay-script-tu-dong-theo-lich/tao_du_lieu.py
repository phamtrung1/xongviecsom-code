"""Tạo dữ liệu giả lập: file đơn hàng mà phần mềm bán hàng xuất ra mỗi tối.

Công ty TNHH Gốm Sứ Bình An (tên giả định) bán từ thứ Hai đến thứ Bảy.
Mỗi ngày bán hàng có một file don_hang_YYYY-MM-DD.csv trong thư mục nguon/.
Thêm một bản "sai mẫu" của ngày 11/12 (cột Thành tiền bị đổi tên).
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(2026)
NGUON = Path("nguon")
SAI_MAU = NGUON / "sai_mau"
SAI_MAU.mkdir(parents=True, exist_ok=True)

SAN_PHAM = {
    "Bộ ấm trà 6 chén": 450_000,
    "Bình hoa men lam": 320_000,
    "Bộ bát 10 cái": 260_000,
    "Đĩa trang trí": 180_000,
    "Cốc sứ in tên": 95_000,
}
KENH = ["Cửa hàng", "Website", "Zalo"]
COT = ["Mã đơn", "Ngày", "Kênh", "Sản phẩm", "Số lượng", "Đơn giá",
       "Thành tiền"]

ngay = date(2026, 12, 1)
so_file = tong_don = 0
stt = 1
while ngay <= date(2026, 12, 14):
    if ngay.weekday() == 6:                      # Chủ nhật nghỉ bán
        ngay += timedelta(days=1)
        continue
    so_don = random.randint(18, 32) + (8 if ngay.weekday() == 5 else 0)
    dong = []
    for _ in range(so_don):
        sp = random.choice(list(SAN_PHAM))
        sl = random.choices([1, 2, 3, 4], weights=[6, 3, 2, 1])[0]
        dong.append([f"BA{stt:05d}", f"{ngay:%d/%m/%Y}",
                     random.choices(KENH, weights=[5, 3, 2])[0], sp, sl,
                     SAN_PHAM[sp], sl * SAN_PHAM[sp]])
        stt += 1
    ten = f"don_hang_{ngay:%Y-%m-%d}.csv"
    with open(NGUON / ten, "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerows([COT] + dong)
    if ngay == date(2026, 12, 11):              # bản xuất lỗi: đổi tên cột
        cot_sai = [("Doanh số" if c == "Thành tiền" else c) for c in COT]
        with open(SAI_MAU / ten, "w", newline="", encoding="utf-8-sig") as f:
            csv.writer(f).writerows([cot_sai] + dong)
    so_file += 1
    tong_don += so_don
    ngay += timedelta(days=1)

print("Công ty TNHH Gốm Sứ Bình An (giả định), seed 2026")
print(f"Đã tạo {so_file} file đơn hàng từ 01/12 đến 14/12/2026,"
      f" {tong_don} đơn")
print("Chủ nhật 06/12 và 13/12 nghỉ bán: không có file")
print("Cột: " + ", ".join(COT))
print("Bản sai mẫu ngày 11/12: cột Thành tiền đổi tên thành Doanh số")
