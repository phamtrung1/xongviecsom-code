"""Cách làm đầu tiên hay nghĩ tới: ghép thẳng hai bảng theo mã đơn."""
import pandas as pd

don = pd.read_excel("don_hang.xlsx")
ke = pd.read_csv("doi_soat_dvvc_a.csv", encoding="utf-8-sig")

ghep = don.merge(ke, left_on="Mã đơn", right_on="Mã đơn shop",
                 how="left", indicator=True)
khong_thay = ghep[ghep["_merge"] == "left_only"]
print(f"Ghép thẳng theo mã: {len(don) - len(khong_thay)}/{len(don)} đơn "
      "tìm thấy trong bảng kê")
print(f"Không tìm thấy: {len(khong_thay)} đơn")

la = [m for m in ke["Mã đơn shop"] if m not in set(don["Mã đơn"])]
print(f"Trong khi bảng kê có {len(la)} mã không khớp từng ký tự, ví dụ:")
for ma in la[:6]:
    print(f"  {ma!r}")
