"""Tạo dữ liệu mẫu: đơn hàng 12 tuần của một cửa hàng đồ gia dụng giả định.

Dữ liệu là GIẢ, tạo ngẫu nhiên với seed cố định: chạy lại luôn ra y như cũ.
"""
import random
from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook

rd = random.Random(20261229)                     # seed cố định
THU_MUC = Path("du_lieu")
THU_MUC.mkdir(exist_ok=True)

KENH = {  # kênh: (số đơn trung bình/ngày, tỷ lệ hoàn trả)
    "Cửa hàng": (14, 0.02), "Website": (9, 0.04),
    "Sàn TMĐ": (17, 0.07), "Zalo": (6, 0.03),
}
HANG = {  # ngành hàng: (đơn giá, sl tối đa, độ phổ biến)
    "Nồi và chảo": (420_000, 3, 26), "Đồ nhựa": (95_000, 8, 24),
    "Máy xay, ép": (890_000, 2, 12), "Dao và kéo": (150_000, 4, 16),
    "Quạt và sưởi": (1_250_000, 2, 8), "Phòng tắm": (210_000, 5, 14),
}
BAT_DAU = date(2026, 10, 5)                      # thứ Hai, tuần 41
SO_TUAN = 12
# Hệ số theo tuần: cuối năm tăng dần, tuần 48 có đợt khuyến mãi
HE_SO = [0.95, 0.96, 1.00, 1.02, 1.00, 1.04, 1.12, 1.30, 1.08, 1.12, 1.18, 1.22]

wb = Workbook()
ws = wb.active
ws.title = "Đơn hàng"
ws.append(["Ngày", "Mã đơn", "Kênh", "Ngành hàng", "Số lượng", "Doanh thu",
           "Trạng thái"])
ma = 120000
so_hoan = 0
for ngay_thu in range(SO_TUAN * 7):
    ngay = BAT_DAU + timedelta(days=ngay_thu)
    cuoi_tuan = 1.25 if ngay.weekday() >= 5 else 1.0
    for kenh, (tb, ty_le_hoan) in KENH.items():
        so_don = max(1, round(rd.gauss(tb * HE_SO[ngay_thu // 7] * cuoi_tuan,
                                       tb * 0.12)))
        for _ in range(so_don):
            ma += 1
            hang = rd.choices(list(HANG), [v[2] for v in HANG.values()])[0]
            gia, sl_max, _ = HANG[hang]
            sl = rd.randint(1, sl_max)
            tien = round(sl * gia * rd.uniform(0.92, 1.0), -3)
            hoan = rd.random() < ty_le_hoan
            so_hoan += hoan
            ws.append([ngay, f"DH{ma}", kenh, hang, sl, int(tien),
                       "Hoàn trả" if hoan else "Hoàn thành"])

for o in ws["A"][1:]:
    o.number_format = "dd/mm/yyyy"
for o in ws["F"][1:]:
    o.number_format = "#,##0"
wb.save(THU_MUC / "don_hang_Q4_2026.xlsx")

cuoi = BAT_DAU + timedelta(days=SO_TUAN * 7 - 1)
print("Đã tạo du_lieu/don_hang_Q4_2026.xlsx (dữ liệu giả lập)")
print(f"Thời gian: {BAT_DAU:%d/%m/%Y} đến {cuoi:%d/%m/%Y} ({SO_TUAN} tuần)")
print(f"Số dòng đơn hàng: {ws.max_row - 1:,}".replace(",", "."))
print(f"Số kênh bán: {len(KENH)} | số ngành hàng: {len(HANG)}")
print(f"Đơn hoàn trả: {so_hoan}")
