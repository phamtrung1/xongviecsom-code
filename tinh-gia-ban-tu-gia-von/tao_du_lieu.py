"""Tạo file sản phẩm GIẢ LẬP của một shop đồ gia dụng giả định "Nhà Gọn".

Dữ liệu tổng hợp, seed cố định 2026: chạy lại lúc nào cũng ra đúng các số.
Cố ý cài vài lỗi hay gặp khi chủ shop tự nhập bảng giá vốn.
"""
import csv
import random
from pathlib import Path

from openpyxl import Workbook

rd = random.Random(2026)
TEN = [
    ("Hộp thủy tinh đựng thực phẩm 3 món", "Nhà bếp", 96_000),
    ("Chảo chống dính 26 cm", "Nhà bếp", 158_000),
    ("Bình giữ nhiệt 500 ml", "Nhà bếp", 74_000),
    ("Kệ gia vị 2 tầng", "Nhà bếp", 118_000),
    ("Bộ dao inox 5 món", "Nhà bếp", 205_000),
    ("Thớt gỗ tre cỡ lớn", "Nhà bếp", 62_000),
    ("Nồi chiên không dầu 6 lít", "Điện gia dụng", 1_250_000),
    ("Máy xay sinh tố mini", "Điện gia dụng", 289_000),
    ("Ấm siêu tốc 1,8 lít", "Điện gia dụng", 176_000),
    ("Đèn ngủ cảm biến", "Điện gia dụng", 48_000),
    ("Quạt sạc mini để bàn", "Điện gia dụng", 135_000),
    ("Móc dán tường (bộ 10)", "Tiện ích", 18_000),
    ("Giỏ đựng đồ giặt gấp gọn", "Tiện ích", 54_000),
    ("Cây lau nhà xoay 360 độ", "Tiện ích", 165_000),
    ("Khăn lau sợi mịn (bộ 5)", "Tiện ích", 39_000),
    ("Túi zip đựng đồ (hộp 50)", "Tiện ích", 27_000),
    ("Kệ úp chén inox", "Nhà bếp", 245_000),
    ("Thảm chùi chân", "Trang trí", 45_000),
    ("Rèm phòng tắm chống nước", "Trang trí", 71_000),
    ("Gối tựa lưng sofa", "Trang trí", 83_000),
    ("Đồng hồ treo tường", "Trang trí", 152_000),
    ("Bộ 6 ly thủy tinh", "Nhà bếp", 88_000),
    ("Hộp khăn giấy gỗ", "Trang trí", 57_000),
    ("Bình xịt tưới cây", "Tiện ích", 32_000),
    ("Hộp cơm giữ nhiệt 3 tầng", "Nhà bếp", 129_000),
    ("Găng tay cao su (5 đôi)", "Tiện ích", 24_000),
    ("Bộ hũ gia vị 6 lọ", "Nhà bếp", 99_000),
    ("Bàn chải vệ sinh nhà tắm", "Tiện ích", 29_000),
    ("Bộ quà tặng gia dụng", "Quà tặng", 310_000),
    ("Kệ để giày 4 tầng", "Tiện ích", 142_000),
]
BIEN_RIENG = {"Trang trí": 0.25, "Quà tặng": 1.00}   # 100%: lỗi cố ý cài
LOI_CHU, LOI_TRONG = "SP021", "SP027"       # giá vốn dạng chữ / bỏ trống

wb = Workbook()
ws = wb.active
ws.title = "Sản phẩm"
COT = ["Mã SP", "Tên sản phẩm", "Nhóm hàng", "Giá vốn", "Biên mong muốn",
       "Giá đang bán"]
ws.append(COT)
xem = []
for i, (ten, nhom, von) in enumerate(TEN, 1):
    ma = f"SP{i:03d}"
    dang_ban = round(von * rd.uniform(1.25, 2.05), -3)
    bien = BIEN_RIENG.get(nhom)
    o_von = von
    if ma == LOI_CHU:
        o_von = f"{von:,}".replace(",", ".")      # chép từ nơi khác: chữ
    if ma == LOI_TRONG:
        o_von = None
    ws.append([ma, ten, nhom, o_von, bien, dang_ban])
    ws.cell(ws.max_row, 5).number_format = "0%"
    ws.cell(ws.max_row, 6).number_format = "#,##0"
    if isinstance(o_von, int):
        ws.cell(ws.max_row, 4).number_format = "#,##0"
    xem.append([ma, ten, nhom, "" if o_von is None else
                f"{o_von:,}".replace(",", ".") if isinstance(o_von, int)
                else o_von, "" if bien is None else f"{bien:.0%}",
                f"{dang_ban:,.0f}".replace(",", ".")])

Path("du_lieu").mkdir(exist_ok=True)
wb.save("du_lieu/san_pham.xlsx")
with open("dau_vao.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows([COT] + xem)

print("Đã tạo du_lieu/san_pham.xlsx (dữ liệu giả lập, seed 2026)")
print(f"{len(TEN)} sản phẩm của shop giả định Nhà Gọn, "
      f"{len({n for _, n, _ in TEN})} nhóm hàng")
print(f"Giá vốn từ {min(v for *_, v in TEN):,} đến "
      f"{max(v for *_, v in TEN):,} đ".replace(",", "."))
print("Biên mong muốn: để trống = mặc định; Trang trí ghi riêng 25%")
print("Các lỗi cài sẵn để kiểm tra script:")
print(f"  {LOI_CHU}: giá vốn lưu dạng chữ '152.000'")
print(f"  {LOI_TRONG}: giá vốn bỏ trống")
print("  SP029: biên mong muốn ghi 100% (ý là 'lãi gấp đôi')")
