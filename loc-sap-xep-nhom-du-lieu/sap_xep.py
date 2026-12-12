"""Bước 3: SẮP XẾP. Một cột, nhiều cấp, và sắp xếp tên tiếng Việt."""
import pandas as pd

from doc_du_lieu import doc_bang, so
from khoa_tieng_viet import khoa, khoa_theo_ten

df = doc_bang()

# 1) Một cột, giảm dần: 5 phiếu lớn nhất
top = df.sort_values("Số tiền", ascending=False).head(5)
print("5 phiếu có số tiền lớn nhất:")
for _, r in top.iterrows():
    print(f"  {r['Số phiếu']}  {r['Phòng ban']:<11}{r['Loại chi phí']:<15}"
          f"{so(r['Số tiền']):>12} đ")

# 2) Nhiều cấp: Phòng ban A-Z, trong mỗi phòng Số tiền giảm dần
nhieu_cap = df.sort_values(["Phòng ban", "Số tiền"],
                           ascending=[True, False])
print("Sắp xếp 2 cấp, thứ tự phòng ban xuất hiện:")
thu_tu = nhieu_cap["Phòng ban"].fillna("(trống)").unique()
print("  " + " → ".join(thu_tu))
print(f"  3 dòng cuối: {', '.join(nhieu_cap.tail(3)['Số phiếu'])}"
      f" (mặc định, ô trống xếp cuối)")

# 3) Tên tiếng Việt: mặc định so theo mã Unicode, không theo bảng chữ cái
ten = pd.Series(df["Nhân viên"].unique())
mac_dinh = ten.sort_values().tolist()
theo_ho = ten.sort_values(key=lambda s: s.map(khoa)).tolist()
theo_ten = ten.sort_values(key=lambda s: s.map(khoa_theo_ten)).tolist()
print(f"{'Mặc định':<20}{'Tiếng Việt, theo họ':<22}Tiếng Việt, theo tên")
for a, b, c in zip(mac_dinh, theo_ho, theo_ten):
    print(f"{a:<20}{b:<22}{c}")
pd.DataFrame({"Mặc định": mac_dinh, "Theo họ (tiếng Việt)": theo_ho,
              "Theo tên (tiếng Việt)": theo_ten}).to_csv("sap_xep_ten.csv",
                                                         index=False)
