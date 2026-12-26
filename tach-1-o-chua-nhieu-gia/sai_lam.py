"""Hai cách tách SAI hay gặp khi có hai cột chứa nhiều giá trị song song.

python sai_lam.py            -> tách lần lượt từng cột (ra quá nhiều dòng)
python sai_lam.py --cung-luc -> tách hai cột cùng lúc khi chưa kiểm tra
"""
import sys

import pandas as pd

from tach import so_vn, tach_ma, tach_so_luong

don = pd.read_excel("du_lieu/don_hang_T11_2026.xlsx", sheet_name="Đơn hàng")
don["Mã hàng"] = don["Mã hàng"].map(tach_ma)
don["Số lượng"] = don["Số lượng"].map(lambda o: tach_so_luong(o) or [])
don = don[don["Mã hàng"].map(len) > 0]
so_ma, so_sl = don["Mã hàng"].map(len), don["Số lượng"].map(len)

if "--cung-luc" in sys.argv:
    try:
        don.explode(["Mã hàng", "Số lượng"])
    except ValueError as loi:
        print("Tách cùng lúc hai cột trên dữ liệu CHƯA kiểm tra:")
        print(f"  pandas dừng lại và báo lỗi: {loi}")
        lech = don[so_ma != so_sl]
        print(f"  Nguyên nhân: {len(lech)} đơn có số mã khác số số lượng:")
        for _, r in lech.iterrows():
            print(f"    {r['Mã đơn']}: {len(r['Mã hàng'])} mã,"
                  f" {len(r['Số lượng'])} số lượng")
        sys.exit(1)
    print("Không có lỗi.")
    sys.exit(0)

hop_le = don[so_ma == so_sl]
vd = hop_le[hop_le["Mã hàng"].map(len) == 3].iloc[[0]]
r = vd.iloc[0]
print(f"Đơn {r['Mã đơn']}: {', '.join(r['Mã hàng'])}"
      f" | số lượng {', '.join(map(str, r['Số lượng']))}")

sai = vd.explode("Mã hàng").explode("Số lượng")
print(f"Tách lần lượt TỪNG cột -> {len(sai)} dòng"
      " (mỗi mã bị ghép với mọi số lượng):")
cap = [f"{m} x {s:>2}" for m, s in zip(sai["Mã hàng"], sai["Số lượng"])]
for k in range(0, len(cap), 3):
    print("  " + "   ".join(cap[k:k + 3]))

dung = vd.explode(["Mã hàng", "Số lượng"])
print(f"Tách CÙNG LÚC hai cột -> {len(dung)} dòng:")
print("  " + "   ".join(f"{m} x {s:>2}" for m, s in
                         zip(dung["Mã hàng"], dung["Số lượng"])))

sai = hop_le.explode("Mã hàng").explode("Số lượng")
dung = hop_le.explode(["Mã hàng", "Số lượng"])
print(f"Trên {len(hop_le)} đơn có số mã bằng số số lượng:")
print(f"  Tách từng cột: {so_vn(len(sai)):>5} dòng,"
      f" tổng số lượng {so_vn(sai['Số lượng'].sum()):>6}")
print(f"  Tách cùng lúc: {so_vn(len(dung)):>5} dòng,"
      f" tổng số lượng {so_vn(dung['Số lượng'].sum()):>6}")
