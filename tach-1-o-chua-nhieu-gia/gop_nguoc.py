"""Chiều ngược lại: gom các dòng hàng về lại MỘT ô cho mỗi đơn.

Dùng khi cần gửi lại bảng gọn (mỗi đơn 1 dòng), và cũng là cách
kiểm tra: ghép ngược phải ra đúng ô gốc (sau khi chuẩn hóa).
"""
import pandas as pd

from tach import tach_ma, tach_so_luong

dong = pd.read_excel("don_hang_tach_dong.xlsx", sheet_name="Từng dòng hàng")
gop = (dong.sort_values(["Mã đơn", "Dòng"])
       .groupby("Mã đơn", as_index=False)
       .agg(**{"Mã hàng": ("Mã hàng", ", ".join),
               "Số lượng": ("Số lượng", lambda s: ", ".join(map(str, s))),
               "Thành tiền": ("Thành tiền", "sum")}))
print(f"Gom {len(dong)} dòng hàng về lại {len(gop)} đơn, mỗi đơn 1 dòng:")
for _, r in gop[gop["Mã hàng"].str.count(",") == 2].head(3).iterrows():
    print(f"  {r['Mã đơn']}  {r['Mã hàng']:<23} {r['Số lượng']}")

goc = pd.read_excel("du_lieu/don_hang_T11_2026.xlsx", sheet_name="Đơn hàng")
goc = goc.set_index("Mã đơn").loc[gop["Mã đơn"]]
ma_goc = goc["Mã hàng"].map(lambda o: ", ".join(tach_ma(o)))
sl_goc = goc["Số lượng"].map(
    lambda o: ", ".join(map(str, tach_so_luong(o) or [])))
khop = (ma_goc.values == gop["Mã hàng"].values) & \
       (sl_goc.values == gop["Số lượng"].values)
print(f"So với ô gốc đã chuẩn hóa: khớp {khop.sum()}/{len(gop)} đơn")
for ma_don in gop.loc[~khop, "Mã đơn"]:
    thieu = [m for m in ma_goc[ma_don].split(", ")
             if m not in gop.set_index("Mã đơn").loc[ma_don, "Mã hàng"]
             .split(", ")]
    print(f"  {ma_don}: thiếu {', '.join(thieu)}"
          " (mã lạ, đang ở sheet Cần kiểm tra)")
