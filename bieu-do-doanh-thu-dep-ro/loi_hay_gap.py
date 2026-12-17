"""Đo bằng số: bốn lỗi hay gặp khiến biểu đồ doanh thu nói sai sự thật."""
import json

import pandas as pd

from tong_hop import TRIEU, doc_du_lieu, so, tong_hop

b = tong_hop(doc_du_lieu())
pct = lambda x: f"{x:+.1f}%".replace(".", ",")

# 1) Cắt trục: cùng số liệu, trục bắt đầu ở 0 hay ở gần giá trị nhỏ nhất
ch = b["cua_hang"]
ten = ch.index[0]
cu, moi = ch.loc[ten, 2025], ch.loc[ten, 2026]
cat = int(min(cu, moi) * 0.9 // 100 * 100)           # điểm cắt trục
gap = (moi - cat) / (cu - cat)
print(f"[1] {ten}, tháng 1–11: 2025 {so(cu)} → 2026 {so(moi)} triệu "
      f"({pct((moi / cu - 1) * 100)})")
lan = lambda x: f"{x:.2f}".replace(".", ",")
print(f"    Trục từ 0: cột 2026 dài gấp {lan(moi / cu)} lần cột 2025")
print(f"    Trục từ {cat:_}".replace("_", ".")
      + f": cột 2026 trông dài gấp {lan(gap)} lần")
json.dump({"ten": ten, "cu": cu, "moi": moi, "cat": cat},
          open("truc_cat.json", "w", encoding="utf-8"), ensure_ascii=False)

# 2) Biểu đồ tròn 8 miếng: các miếng nhỏ gần bằng nhau, mắt khó so
n = b["nhom"]["Tỷ trọng %"]
nho = n.tail(4)
print(f"[2] Tròn 8 phần: 4 miếng nhỏ nhất từ {so(nho.min())}% "
      f"đến {so(nho.max())}%, chênh {so(nho.max() - nho.min())} điểm")
print(f"    {nho.index[-2]} {so(nho.iloc[-2])}% và {nho.index[-1]} "
      f"{so(nho.iloc[-1])}%: chênh {so(nho.iloc[-2] - nho.iloc[-1])} điểm")

# 3) Tháng chưa kết thúc: để nguyên thì đường đi xuống như sụt giảm thật
raw = pd.read_csv("du_lieu/ban_hang_2025_2026.csv")
raw["Ngày"] = pd.to_datetime(raw["Ngày"], format="%d/%m/%Y")
thang = raw.groupby(raw["Ngày"].dt.to_period("M"))["Thành tiền"].sum() / TRIEU
t11, t12 = thang.iloc[-2], thang.iloc[-1]
print(f"[3] Tháng 12/2026 (16 ngày): {so(t12)} triệu; tháng 11: {so(t11)} "
      f"triệu")
tut = f"{(1 - t12 / t11) * 100:.1f}".replace(".", ",")
print(f"    Vẽ luôn tháng dở dang: đường trông như tụt {tut}%")

# 4) Tết lệch tháng: so từng tháng 1, 2 dễ hiểu sai; gộp 2 tháng mới công bằng
t = b["thang"]
for th in (1, 2):
    print(f"[4] Tháng {th}: 2026 so với 2025 "
          f"{pct((t.loc[th, 2026] / t.loc[th, 2025] - 1) * 100)}")
g25, g26 = t.loc[[1, 2], 2025].sum(), t.loc[[1, 2], 2026].sum()
print(f"    Gộp tháng 1 + 2: {so(g25)} → {so(g26)} triệu "
      f"({pct((g26 / g25 - 1) * 100)})")
