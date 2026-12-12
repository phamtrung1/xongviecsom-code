"""Cho thấy pivot_table âm thầm bỏ các dòng có ô nhóm bị trống (dropna)."""
import pandas as pd

df = pd.read_csv("du_lieu/don_hang_Q3_2026.csv")
goc = int(df["Doanh thu"].sum())
pv = pd.pivot_table(df, index="Chi nhánh", columns="Nhóm hàng",
                    values="Doanh thu", aggfunc="sum", margins=True,
                    margins_name="Tổng")
tong_pv = int(pv.loc["Tổng", "Tổng"])
tien = lambda x: f"{x:,}".replace(",", ".")
print("Pivot KHÔNG xử lý ô trống:")
print(f"  Tổng dữ liệu gốc : {tien(goc)} đồng")
print(f"  Tổng trong pivot : {tien(tong_pv)} đồng")
print(f"  Bị bỏ sót        : {tien(goc - tong_pv)} đồng"
      f" ({df['Chi nhánh'].isna().sum()} dòng)")
pv1 = pd.pivot_table(df, index="Chi nhánh", columns="Nhóm hàng",
                     values="Doanh thu", aggfunc="sum", dropna=False,
                     margins=True, margins_name="Tổng")
print("Thử dropna=False, các hàng của pivot:")
print(f"  {list(pv1.index)}")
print(f"  tổng ô góc {tien(int(pv1.loc['Tổng', 'Tổng']))} đồng")
pv2 = pd.pivot_table(df.fillna({"Chi nhánh": "(Chưa rõ)"}), index="Chi nhánh",
                     columns="Nhóm hàng", values="Doanh thu", aggfunc="sum",
                     margins=True, margins_name="Tổng")
print(f"Cách 2: điền '(Chưa rõ)' trước khi pivot: {tien(int(pv2.loc['Tổng', 'Tổng']))} đồng")
