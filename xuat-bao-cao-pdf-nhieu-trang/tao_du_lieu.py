"""Tạo file Excel vận đơn giả lập tháng 11/2026 (seed cố định, không phải dữ liệu thật)."""
import datetime as dt
import random
from pathlib import Path

from openpyxl import Workbook

rd = random.Random(1103)
TINH = {  # tỉnh nhận: (tỷ trọng, số ngày cam kết giao, cước cơ bản)
    "TP. Hồ Chí Minh": (25, 1, 18000), "Hà Nội": (22, 1, 18000),
    "Đà Nẵng": (8, 2, 26000), "Hải Phòng": (7, 2, 26000),
    "Cần Thơ": (6, 2, 28000), "Đồng Nai": (6, 2, 24000),
    "Khánh Hòa": (5, 3, 32000), "Nghệ An": (5, 3, 32000),
    "Huế": (4, 3, 32000), "Quảng Ninh": (4, 2, 28000),
    "Lâm Đồng": (4, 3, 34000), "Thái Nguyên": (4, 2, 28000)}
LY_DO = ["Không liên lạc được người nhận", "Người nhận từ chối nhận hàng",
         "Sai địa chỉ, không tìm được nhà"]
DAU, CUOI = dt.date(2026, 11, 1), dt.date(2026, 11, 30)

dong = []
ten_tinh, ty_trong = list(TINH), [v[0] for v in TINH.values()]
ngay = DAU
while ngay <= CUOI:
    so_don = rd.randint(30, 42) if ngay.weekday() < 6 else rd.randint(18, 26)
    if ngay.day in (11, 12):                       # đợt sale 11/11
        so_don = rd.randint(115, 130)
    for _ in range(so_don):
        tinh = rd.choices(ten_tinh, ty_trong)[0]
        _, cam_ket, cuoc = TINH[tinh]
        han = ngay + dt.timedelta(days=cam_ket)
        p_tre = 0.35 if ngay.day in (11, 12, 13) else 0.07
        tre = rd.choices([1, 2, 3], [6, 3, 1])[0] if rd.random() < p_tre else 0
        som = rd.random() < 0.3 and cam_ket > 1
        ngay_giao = han + dt.timedelta(days=tre - (1 if som and not tre else 0))
        r = rd.random()
        if ngay_giao > dt.date(2026, 11, 30) and r < 0.8:
            trang_thai, ngay_giao, ly_do = "Đang giao", None, None
        elif r < 0.05:
            trang_thai, ngay_giao, ly_do = "Hoàn hàng", None, rd.choice(LY_DO)
        else:
            trang_thai, ly_do = "Đã giao", None
        cuoc += rd.choice([0, 0, 0, 5000, 12000])     # phụ phí cân nặng
        dong.append([None, ngay, tinh, han, ngay_giao, trang_thai, ly_do, cuoc])
    ngay += dt.timedelta(days=1)

for i, d in enumerate(dong, 1):
    d[0] = f"SH2611-{i:04d}"
# Bẫy 1: ba dòng gõ nhầm năm ngày giao (2025 thay vì 2026)
for i in (88, 517, 1003):
    while dong[i][5] != "Đã giao":
        i += 1
    dong[i][4] = dong[i][4].replace(year=2025)
# Bẫy 2: hai vận đơn bị xuất trùng hai lần
dong.insert(301, list(dong[300]))
dong.insert(902, list(dong[901]))


def ghi(duong_dan, tieu_de):
    wb = Workbook()
    ws = wb.active
    ws.title = "Vận đơn"
    ws.append(tieu_de)
    for d in dong:
        ws.append(d)
    for cot in "BDE":
        for o in ws[cot][1:]:
            o.number_format = "dd/mm/yyyy"
    wb.save(duong_dan)


TIEU_DE = ["Mã vận đơn", "Ngày tạo", "Tỉnh nhận", "Hạn giao", "Ngày giao",
           "Trạng thái", "Lý do hoàn", "Cước"]
Path("du_lieu").mkdir(exist_ok=True)
ghi("du_lieu/van_don_T11_2026.xlsx", TIEU_DE)
# Bản lỗi: một cột bị đổi tên, như khi ai đó sửa tiêu đề trước khi gửi
doi = ["Ngày giao hàng" if c == "Ngày giao" else c for c in TIEU_DE]
ghi("du_lieu/van_don_doi_ten_cot.xlsx", doi)

dem = {}
for d in dong:
    dem[d[5]] = dem.get(d[5], 0) + 1
print(f"Đã tạo du_lieu/van_don_T11_2026.xlsx: {len(dong):,} dòng".replace(",", "."))
print(f"Kỳ: {DAU:%d/%m/%Y} – {CUOI:%d/%m/%Y}, {len(TINH)} tỉnh, thành nhận hàng")
for k in ("Đã giao", "Hoàn hàng", "Đang giao"):
    print(f"  {k:<10} {dem[k]:>5}")
print("Bẫy cài sẵn: 3 dòng gõ nhầm năm ngày giao, 2 vận đơn bị trùng")
print("Bản lỗi: du_lieu/van_don_doi_ten_cot.xlsx (cột Ngày giao bị đổi tên)")
