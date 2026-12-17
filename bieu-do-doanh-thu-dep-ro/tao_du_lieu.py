"""Tạo dữ liệu GIẢ LẬP: file xuất từ phần mềm bán hàng của một chuỗi 4 cửa hàng
đồ gia dụng (tên công ty giả định), từ 01/01/2025 đến 16/12/2026, kèm file
chỉ tiêu doanh thu từng tháng năm 2026. Seed cố định: chạy lại ra đúng số cũ."""
import datetime as dt
import random
from pathlib import Path

import pandas as pd

rng = random.Random(56)
OUT = Path("du_lieu")
OUT.mkdir(exist_ok=True)

CUA_HANG = {  # tên: (hệ số quy mô, tăng trưởng 2026 so với 2025)
    "Cầu Giấy": (1.30, 1.08), "Lê Chân": (1.00, 0.95),
    "Hải Châu": (0.85, 1.18), "Biên Hòa": (0.75, 1.10)}
NHOM_HANG = {  # tên: (tỷ lệ số dòng, giá bình quân một sản phẩm, đồng)
    "Nồi, chảo": (0.17, 690_000), "Đồ điện nhỏ": (0.11, 1_150_000),
    "Bình giữ nhiệt": (0.15, 380_000), "Hộp đựng thực phẩm": (0.14, 290_000),
    "Dao, kéo": (0.11, 260_000), "Đồ nhựa": (0.12, 190_000),
    "Khăn, vải bếp": (0.11, 150_000), "Phụ kiện bếp": (0.09, 170_000)}
TET = {2025: dt.date(2025, 1, 29), 2026: dt.date(2026, 2, 17)}
TU, DEN = dt.date(2025, 1, 1), dt.date(2026, 12, 16)


def he_so_ngay(d: dt.date) -> float:
    """Mùa vụ giả định: sắm Tết, nghỉ Tết, hè chậm, khuyến mãi 11/11."""
    k = (d - TET[d.year]).days
    if -20 <= k < 0:
        return 1.7
    if 0 <= k <= 6:
        return 0.2
    if 7 <= k <= 14:
        return 0.8
    return {6: 0.92, 7: 0.9, 8: 0.93, 11: 1.12, 12: 1.05}.get(d.month, 1.0)


dong, so_hd, d = [], 0, TU
ten_nhom, ty_le = list(NHOM_HANG), [v[0] for v in NHOM_HANG.values()]
while d <= DEN:
    for ch, (quy_mo, tang) in CUA_HANG.items():
        muc = 13 * quy_mo * he_so_ngay(d) * (tang if d.year == 2026 else 1)
        for _ in range(max(0, round(rng.gauss(muc, muc * 0.25)))):
            so_hd += 1
            nhom = rng.choices(ten_nhom, ty_le)[0]
            sl = rng.choice([1, 1, 1, 2, 2, 3])
            gia = NHOM_HANG[nhom][1] * rng.uniform(0.6, 1.5)
            dong.append([d.strftime("%d/%m/%Y"), f"HD{so_hd:06d}", ch, nhom,
                         sl, round(sl * gia, -3)])
    d += dt.timedelta(days=1)

ban = pd.DataFrame(dong, columns=["Ngày", "Số HĐ", "Cửa hàng", "Nhóm hàng",
                                  "Số lượng", "Thành tiền"])
ban.to_csv(OUT / "ban_hang_2025_2026.csv", index=False)

# Chỉ tiêu 2026: doanh thu cùng tháng 2025 tăng 6%, làm tròn tới 10 triệu
ngay = pd.to_datetime(ban["Ngày"], format="%d/%m/%Y")
nam25 = ban[ngay.dt.year == 2025].groupby(ngay.dt.month)["Thành tiền"].sum()
chi_tieu = pd.DataFrame({"Tháng": [f"{t:02d}/2026" for t in range(1, 13)],
                         "Chỉ tiêu (đồng)": [int(round(v * 1.06, -7))
                                             for v in nam25]})
chi_tieu.to_csv(OUT / "chi_tieu_2026.csv", index=False)

print("Dữ liệu GIẢ LẬP (seed 56), công ty giả định, 4 cửa hàng, 8 nhóm hàng")
print(f"ban_hang_2025_2026.csv: {len(ban):,} dòng hóa đơn".replace(",", "."))
print(f"  từ {ban['Ngày'].iloc[0]} đến {ban['Ngày'].iloc[-1]}")
tong = f"{ban['Thành tiền'].sum():,.0f}".replace(",", ".")
print(f"  tổng thành tiền: {tong} đồng")
print(f"chi_tieu_2026.csv: {len(chi_tieu)} tháng chỉ tiêu năm 2026")
