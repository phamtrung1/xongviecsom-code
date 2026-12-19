"""Cách gộp "ngây thơ": merge thẳng theo mã NV, không làm sạch, không kiểm tra.

Chỉ để so sánh. Đừng dùng cách này cho bảng lương thật.
"""
import pandas as pd

cong = pd.read_excel("du_lieu/bang_cong_T11_2026.xlsx")
ho_so = pd.read_excel("du_lieu/ho_so_luong.xlsx")
g = cong.merge(ho_so, on="Mã NV")           # mặc định: chỉ giữ mã khớp 2 bên
ngay = pd.to_numeric(g["Ngày đi làm"], errors="coerce") + g["Nghỉ phép"]
g["Lương ngày công"] = g["Lương chính"] / 21 * ngay


def tien(x):
    return f"{x:,.0f}".replace(",", ".")


print(f"Bảng công {len(cong)} dòng + hồ sơ {len(ho_so)} dòng "
      f"-> gộp được {len(g)} dòng")
mat = sorted(set(cong["Mã NV"]) - set(g["Mã NV"]))
print(f"Biến mất, không báo lỗi: {len(mat)} người {mat}")
trong = g[g["Lương ngày công"].isna()]
print(f"Lương ngày công bị trống (NaN): {list(trong['Mã NV'])}")
vuot = g[g["Lương ngày công"].round() > g["Lương chính"]]
print(f"Lương ngày công cao hơn cả lương chính: {list(vuot['Mã NV'])}")
print(f"Tổng lương ngày công: {tien(g['Lương ngày công'].sum())} đồng "
      "(NaN bị bỏ qua, không ai hay)")
