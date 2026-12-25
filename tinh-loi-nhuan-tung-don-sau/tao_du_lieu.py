"""Tạo dữ liệu GIẢ LẬP cho shop đồ gỗ nhà bếp "Nhà Mộc Lam" (tên giả định):
- du_lieu/gia_von.xlsx: danh mục sản phẩm và giá vốn
- du_lieu/don_hang_T11_2026.csv: file đơn hàng tháng 11/2026, mỗi dòng một
  sản phẩm; cột cấp đơn (giảm giá, phí ship) lặp lại trên mọi dòng của đơn."""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

random.seed(1126)
Path("du_lieu").mkdir(exist_ok=True)

# Mã SKU, tên, giá bán, giá vốn, phí ship thực tế khi gửi riêng món đó
SAN_PHAM = [
    ("MOC-01", "Muỗng gỗ (bộ 5)", 39_000, 17_000, 22_000),
    ("MOC-02", "Đũa gỗ (10 đôi)", 45_000, 21_000, 22_000),
    ("MOC-03", "Thớt gỗ tròn 30cm", 159_000, 82_000, 30_000),
    ("MOC-04", "Thớt gỗ chữ nhật", 189_000, 98_000, 32_000),
    ("MOC-05", "Khay tre 2 tầng", 249_000, 121_000, 38_000),
    ("MOC-06", "Hộp gia vị tre", 135_000, 64_000, 28_000),
    ("MOC-07", "Lót ly gỗ (6 cái)", 29_000, 11_000, 20_000),
    ("MOC-08", "Giá để dao gỗ", 219_000, 109_000, 34_000),
    ("MOC-09", "Bát gỗ trộn salad", 99_000, 47_000, 26_000),
    ("MOC-10", "Kệ gia vị 3 tầng", 329_000, 176_000, 45_000),
    ("MOC-11", "Móc treo gỗ dán tường", 25_000, 9_000, 20_000),
    ("MOC-12", "Set quà thớt + muỗng", 279_000, 139_000, 36_000),
]
TRONG_SO = [9, 7, 8, 6, 4, 6, 9, 3, 6, 2, 8, 3]   # món rẻ bán nhiều hơn

pd.DataFrame([(m, t, v) for m, t, _, v, _ in SAN_PHAM],
             columns=["Mã SKU", "Tên sản phẩm", "Giá vốn"]).to_excel(
    "du_lieu/gia_von.xlsx", index=False)


def vnd(so):                       # 189000 -> "189.000" như file xuất từ sàn
    return f"{so:,}".replace(",", ".")


dong, so_dong_lap = [], 0
trang_thai_dem = {"Hoàn thành": 0, "Hoàn hàng": 0, "Đã hủy": 0}
for i in range(1, 641):
    ma = f"DH11{i:04d}"
    ngay = date(2026, 11, 1) + timedelta(days=random.randrange(30))
    kenh = random.choices(["Sàn Cam", "Sàn Xanh", "Website"], [50, 30, 20])[0]
    tt = random.choices(list(trang_thai_dem), [90, 5, 5])[0]
    trang_thai_dem[tt] += 1
    so_mon = random.choices([1, 2, 3], [65, 27, 8])[0]
    mon = sorted(set(random.choices(range(len(SAN_PHAM)), TRONG_SO,
                                    k=so_mon)))
    cac_dong = []
    for j in mon:
        sku, ten, gia, _, _ = SAN_PHAM[j]
        sl = random.choices([1, 2, 3], [70, 20, 10] if gia < 60_000
                            else [88, 10, 2])[0]
        cac_dong.append((sku, ten, sl, gia))
    tien_hang = sum(sl * gia for _, _, sl, gia in cac_dong)
    ship = max(SAN_PHAM[j][4] for j in mon) + 4_000 * (len(mon) - 1)
    if kenh == "Website":
        ship_khach = 0 if tien_hang >= 300_000 else 30_000
        giam = random.choice([0, 0, 0, 10_000]) if tien_hang >= 150_000 else 0
    else:
        ship_khach = random.choice([0, 0, 10_000, 15_000, ship])
        giam = random.choice([0, 0, 0, 5_000, 10_000, 15_000]) \
            if tien_hang >= 100_000 else random.choice([0, 0, 0, 2_000])
    so_dong_lap += len(cac_dong) - 1
    for sku, ten, sl, gia in cac_dong:
        dong.append([ma, ngay.strftime("%d/%m/%Y"), kenh, tt, sku, ten, sl,
                     vnd(gia), vnd(giam), vnd(ship_khach), vnd(ship)])

COT = ["Mã đơn hàng", "Ngày đặt", "Kênh bán", "Trạng thái", "Mã SKU",
       "Tên sản phẩm", "Số lượng", "Đơn giá", "Giảm giá của shop",
       "Phí ship khách trả", "Phí ship thực tế"]
bang = pd.DataFrame(dong, columns=COT)
bang.to_csv("du_lieu/don_hang_T11_2026.csv", index=False, encoding="utf-8-sig")

# Bản xem cho video: 6 dòng bắt đầu từ đơn nhiều sản phẩm đầu tiên
dau = bang["Mã đơn hàng"].duplicated(keep=False).idxmax()
bang.loc[dau:dau + 5, ["Mã đơn hàng", "Kênh bán", "Mã SKU", "Số lượng",
                       "Đơn giá", "Phí ship khách trả", "Phí ship thực tế"]
         ].to_csv("don_tho_xem.csv", index=False)

print("Dữ liệu giả lập · shop Nhà Mộc Lam · tháng 11/2026 · seed 1126")
print(f"  gia_von.xlsx          : {len(SAN_PHAM)} sản phẩm")
print(f"  don_hang_T11_2026.csv : {bang['Mã đơn hàng'].nunique()} đơn, "
      f"{len(bang)} dòng sản phẩm")
print(f"  Kênh bán: " + ", ".join(
    f"{k} {v}" for k, v in bang.drop_duplicates("Mã đơn hàng")["Kênh bán"]
    .value_counts().items()) + " đơn")
print("  Trạng thái: " + ", ".join(f"{k} {v}" for k, v in
                                     trang_thai_dem.items()))
print(f"  Đơn nhiều sản phẩm lặp phí ship trên {so_dong_lap} dòng thừa")
print("Bản xem don_tho_xem.csv (từ đơn nhiều sản phẩm đầu tiên):")
for _, r in bang.loc[dau:dau + 5].iterrows():
    print(f"  {r['Mã đơn hàng']} {r['Kênh bán']:<9}{r['Mã SKU']} x{r['Số lượng']}"
          f"{r['Đơn giá']:>9}  ship khách {r['Phí ship khách trả']:>6}"
          f"  thực tế {r['Phí ship thực tế']}")
