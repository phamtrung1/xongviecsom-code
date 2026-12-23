"""Truy lại một khách "Sắp rời bỏ": từ các dòng đơn thô đến điểm và nhóm."""
import pandas as pd

import quy_tac as Q
from rfm import FILE, chay, che, chuan_hoa_sdt, doc_don_hang, so

tho = doc_don_hang(FILE)
tho["khach"] = tho["sdt"].map(chuan_hoa_sdt)
df, _, _, rfm, _ = chay()
kieu_ghi = df.groupby("khach")["sdt"].nunique()
ung_vien = rfm[(rfm["nhom"] == "Sắp rời bỏ") & (kieu_ghi[rfm.index] >= 3)
               & rfm["so_don"].between(5, 8)]
ma = ung_vien["tong_tien"].idxmax()
r = rfm.loc[ma]
dong = tho[tho["khach"] == ma].sort_values("ngay")
print(f"Khách {che(ma)} · {len(dong)} dòng trong file gốc:")
for _, d in dong.iterrows():
    print(f"  {d['ma_don']} {d['ngay']:%d/%m/%Y} {che(d['sdt']):<14}"
          f"{d['ten']:<17}{so(d['tien']):>10} {d['trang_thai']}")
print(f"Gộp {dong['sdt'].nunique()} kiểu ghi số thành 1 khách · tính "
      f"{r.so_don} đơn Hoàn thành")
print(f"Lần mua cuối {r.lan_cuoi:%d/%m/%Y} -> {r.so_ngay} ngày đến "
      f"{Q.NGAY_CHOT:%d/%m/%Y} -> điểm R = {r.diem_r}")
print(f"{r.so_don} đơn -> điểm F = {r.diem_f} · tổng {so(r.tong_tien)} đ "
      f"-> điểm M = {r.diem_m}")
print(f"Nhóm: {r.nhom} · gợi ý: {r.goi_y}")
