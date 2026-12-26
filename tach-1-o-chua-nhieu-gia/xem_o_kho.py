"""Mở file đơn hàng ra xem y nguyên, và thử đếm khi CHƯA tách ô."""
from collections import Counter

import pandas as pd

from tach import hien, tach_ma

don = pd.read_excel("du_lieu/don_hang_T11_2026.xlsx", sheet_name="Đơn hàng")
print(f"{len(don)} dòng, {len(don.columns)} cột: {', '.join(don.columns[:4])},")
print(f"  {', '.join(don.columns[4:])}")
print("Ô Mã hàng và Số lượng y nguyên (↵ là xuống dòng trong ô):")

ma = don["Mã hàng"]
KIEU = [
    ("1 mã", lambda s: "," not in s and ";" not in s and "\n" not in s),
    ("phẩy", lambda s: ", " in s and s.isupper() and not s.endswith(" ")),
    ("phẩy liền", lambda s: "," in s and ", " not in s),
    ("chấm phẩy", lambda s: ";" in s),
    ("xuống dòng", lambda s: "\n" in s),
    ("dư phẩy cuối", lambda s: s.endswith(", ")),
    ("viết thường", lambda s: s.islower()),
]
for nhan, dieu_kien in KIEU:
    i = next(k for k, s in ma.items() if isinstance(s, str) and dieu_kien(s))
    r = don.loc[i]
    print(f"  {r['Mã đơn']} {nhan:<12} {hien(r['Mã hàng']):<29}"
          f" {hien(r['Số lượng'])}")
i = ma.isna().idxmax()
print(f"  {don.loc[i, 'Mã đơn']} {'ô trống':<12} {hien(ma[i]):<29}"
      f" Ghi chú: {don.loc[i, 'Ghi chú']}")

# Thử đếm số đơn có một mã hàng khi chưa tách
ds = ma.map(tach_ma)
dem = Counter(m for l in ds for m in set(l))
chu = ma.astype(str)
chenh = {m: n - chu.str.contains(m, regex=False).sum() for m, n in dem.items()}
ma_vd = max(dem, key=lambda m: (chenh[m], dem[m]))
print(f"Đếm số đơn có mã {ma_vd} khi CHƯA tách ô:")
print(f"  Lọc ô đúng bằng {ma_vd}:               "
      f"{(chu.str.strip() == ma_vd).sum():>3} đơn")
print(f"  Tìm chữ {ma_vd} (phân biệt hoa thường): "
      f"{chu.str.contains(ma_vd, regex=False).sum():>3} đơn")
print(f"  Đáp án đúng sau khi tách từng mã:      {dem[ma_vd]:>3} đơn")
print(f"Đếm theo dòng: {len(don)} dòng · số mã hàng thật trong các ô:"
      f" {sum(len(l) for l in ds)}")
