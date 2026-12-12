"""Bước 4: NHÓM dữ liệu (giống SUMIFS, COUNTIFS, Subtotal) và ghi kết quả
ra một file Excel nhiều sheet."""
import pandas as pd

from doc_du_lieu import doc_bang, so

df = doc_bang()

# 1) Theo phòng ban: đếm, cộng, trung bình, lớn nhất trong một lần
theo_phong = (df.groupby("Phòng ban")
              .agg(so_phieu=("Số phiếu", "count"),
                   tong_tien=("Số tiền", "sum"),
                   trung_binh=("Số tiền", "mean"),
                   lon_nhat=("Số tiền", "max"))
              .sort_values("tong_tien", ascending=False))
print("Theo phòng ban (groupby mặc định):")
for phong, r in theo_phong.iterrows():
    print(f"  {phong:<12}{int(r['so_phieu']):>4} phiếu"
          f"{so(r['tong_tien']):>15} đ"
          f"   TB{so(round(r['trung_binh'], -3)):>11} đ")
lech = df["Số tiền"].sum() - theo_phong["tong_tien"].sum()
print(f"  Cộng các nhóm thiếu {so(lech)} đ so với cả bảng!")

# 2) Sửa: giữ cả nhóm "trống" bằng dropna=False
du = df.groupby("Phòng ban", dropna=False)["Số tiền"].agg(["count", "sum"])
trong = du[du.index.isna()]
print(f"  dropna=False: thêm nhóm trống {int(trong['count'].iloc[0])} phiếu,"
      f" {so(trong['sum'].iloc[0])} đ; tổng khớp: "
      f"{du['sum'].sum() == df['Số tiền'].sum()}")

# 3) Theo tháng (giống SUMIFS với điều kiện ngày)
theo_thang = df.groupby(df["Ngày"].dt.month)["Số tiền"].agg(["count", "sum"])
print("Theo tháng:")
for thang, r in theo_thang.iterrows():
    print(f"  Tháng {thang}: {r['count']:>4} phiếu{so(r['sum']):>15} đ")

# 4) Đếm theo hai cột (giống COUNTIFS): phòng ban x trạng thái
dem = (df.groupby(["Phòng ban", "Trạng thái"]).size()
       .unstack(fill_value=0))
print("Số phiếu theo phòng ban và trạng thái:")
print("  " + dem.to_string().replace("\n", "\n  "))

# 5) Phiếu lớn nhất của MỖI phòng: sắp xếp rồi lấy dòng đầu mỗi nhóm
lon_nhat = (df.sort_values("Số tiền", ascending=False)
            .groupby("Phòng ban").head(1))
print("Phiếu lớn nhất của mỗi phòng:")
for _, r in lon_nhat.iterrows():
    print(f"  {r['Phòng ban']:<12}{r['Số phiếu']}  {r['Diễn giải']:<24}"
          f"{so(r['Số tiền']):>11} đ")

# Ghi ra một file Excel, mỗi bảng một sheet
bang = theo_phong.rename(columns={
    "so_phieu": "Số phiếu", "tong_tien": "Tổng tiền",
    "trung_binh": "Trung bình", "lon_nhat": "Lớn nhất"}).round(0)
with pd.ExcelWriter("bao_cao_chi_phi_Q3_2026.xlsx") as w:
    bang.to_excel(w, sheet_name="Theo phòng ban")
    theo_thang.rename(columns={"count": "Số phiếu", "sum": "Tổng tiền"}) \
        .rename_axis("Tháng").to_excel(w, sheet_name="Theo tháng")
    dem.to_excel(w, sheet_name="Phòng ban x trạng thái")
    lon_nhat.to_excel(w, sheet_name="Lớn nhất mỗi phòng", index=False)
    (df[df["Trạng thái"] == "Chờ duyệt"].sort_values("Ngày")
     .to_excel(w, sheet_name="Chờ duyệt", index=False))
print("Đã ghi bao_cao_chi_phi_Q3_2026.xlsx (5 sheet)")
