"""Doanh thu theo mã tỉnh: để pandas tự xử lý ô trống và lọc theo quy định."""
import json

import pandas as pd

import quy_dinh as qd
from thieu import doc_file, o_khong_phai_so, o_thieu, so

FILE = "du_lieu/don_hang_T10_2026.csv"

# CÁCH 1: đọc mặc định, nhân số lượng với đơn giá, gộp theo mã tỉnh
tho = pd.read_csv(FILE, encoding="utf-8-sig")
tien1 = (pd.to_numeric(tho["Số lượng"], errors="coerce")
         * pd.to_numeric(tho["Đơn giá"], errors="coerce"))
ds1 = tien1.groupby(tho["Mã tỉnh"]).sum()
tinh_duoc1 = int((tien1.notna() & tho["Mã tỉnh"].notna()).sum())
print("Cách 1: để pandas tự xử lý ô trống")
print(f"  Đơn được cộng vào: {so(tinh_duoc1)}, "
      f"tổng {so(int(ds1.sum()))} đồng, {len(ds1)} nhóm")
la = [t for t in ds1.index if t.strip().lower() in qd.TOKEN_THIEU]
print("  Nhóm mã tỉnh thực chất là ô thiếu:", ", ".join(repr(t) for t in la))
print(f"  Có nhóm NA (Nghệ An) không: {'NA' in ds1.index}")

# CÁCH 2: đọc mọi ô là chữ, loại đơn thiếu ba cột cần cho báo cáo
df = doc_file(FILE)
thieu = o_thieu(df)
sai = o_khong_phai_so(df, thieu[qd.BAT_BUOC])
hong = thieu[qd.CHO_DOANH_THU].any(axis=1) | sai.any(axis=1)
ok = df[~hong]
tien2 = ok["Số lượng"].astype(int) * ok["Đơn giá"].astype(int)
ds2 = tien2.groupby(ok["Mã tỉnh"]).sum().sort_values(ascending=False)
print("Cách 2: lọc đơn thiếu mã tỉnh, số lượng hoặc đơn giá")
print(f"  Đơn được cộng vào: {so(len(ok))}, "
      f"tổng {so(int(ds2.sum()))} đồng, {len(ds2)} nhóm")
print(f"  Đơn chưa tính được: {so(int(hong.sum()))}, "
      "cần bổ sung rồi tính lại")
print(f"  Nhóm NA (Nghệ An): {so(int(ds2.get('NA', 0)))} đồng")
chenh = int(ds2.sum()) - int(ds1.sum())
huong = "cao hơn" if chenh > 0 else "thấp hơn"
print(f"  Tổng của cách 2 {huong} cách 1: {so(abs(chenh))} đồng")

# Bảng so sánh theo mã tỉnh để minh họa
dong = []
for t in list(ds2.index) + [t for t in ds1.index if t not in ds2.index]:
    gia = lambda s: so(int(s[t])) if t in s.index else "không có"
    dong.append([repr(t) if t not in ds2.index else t, gia(ds1), gia(ds2)])
pd.DataFrame(dong, columns=["Mã tỉnh", "Cách 1 (đồng)",
                            "Cách 2 (đồng)"]).to_csv(
    "doanh_thu_tinh.csv", index=False, encoding="utf-8")
json.dump([{"label": t, "value": int(v) // 1000} for t, v in ds2.items()],
          open("doanh_thu.json", "w", encoding="utf-8"), ensure_ascii=False)
print("Đã xuất doanh_thu_tinh.csv và doanh_thu.json")
