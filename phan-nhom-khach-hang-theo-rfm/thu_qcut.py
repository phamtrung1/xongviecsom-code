"""Vì sao điểm tần suất dùng mốc cố định, không chia 5 phần bằng nhau."""
import textwrap

import pandas as pd

from rfm import FILE, doc_don_hang, lam_sach, tinh_rfm

df, _, _ = lam_sach(doc_don_hang(FILE))
rfm = tinh_rfm(df)
dem = rfm["so_don"].value_counts().sort_index()
print(f"Số khách theo số đơn ({len(rfm)} khách):")
print("  " + " · ".join(f"{k} đơn: {v}" for k, v in dem.head(5).items()))
print(f"  Khách chỉ mua 1 đơn chiếm {dem[1] / len(rfm) * 100:.1f}%"
      .replace(".", ","))

print("Thử pd.qcut(số đơn, 5) để chia 5 phần bằng nhau:")
try:
    pd.qcut(rfm["so_don"], 5, labels=[1, 2, 3, 4, 5])
except ValueError as loi:
    for d in textwrap.wrap(f"ValueError: {loi}", 74)[:3]:
        print("  " + d)

# Cách "chữa cháy" hay gặp trên mạng: xếp hạng trước rồi mới chia
ep = pd.qcut(rfm["so_don"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5])
mot_don = ep[rfm["so_don"] == 1].astype(int).value_counts().sort_index()
print("Ép chia bằng rank(method='first'): khách cùng mua đúng 1 đơn")
print("  lại nhận điểm " + ", ".join(f"{k} ({v} khách)"
                                    for k, v in mot_don.items()))
print("Mốc cố định trong quy_tac.py: 1 đơn luôn là 1 điểm, công bằng hơn")
