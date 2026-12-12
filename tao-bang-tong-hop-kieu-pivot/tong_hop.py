"""Tạo bảng tổng hợp kiểu Pivot Table từ file đơn hàng bằng pandas."""
import sys

import pandas as pd

FILE = sys.argv[1] if len(sys.argv) > 1 else "du_lieu/don_hang_Q3_2026.csv"
RA = "bao_cao_pivot_Q3_2026.xlsx"
CHUA_RO = "(Chưa rõ)"


def tien(x):
    return f"{x:,.0f}".replace(",", ".")


# --- 1. Đọc và kiểm tra ---------------------------------------------------
df = pd.read_csv(FILE, dtype=str)
thieu = {"Mã đơn", "Ngày", "Chi nhánh", "Nhóm hàng", "Số lượng",
         "Doanh thu"} - set(df.columns)
if thieu:
    sys.exit(f"Thiếu cột: {', '.join(sorted(thieu))}")
for cot in ["Số lượng", "Doanh thu"]:
    so = pd.to_numeric(df[cot], errors="coerce")
    sai = so.isna() & df[cot].notna()
    if sai.any():
        sys.exit(f"Cột {cot}: {sai.sum()} ô không phải số, "
                 f"ví dụ {df.loc[sai.idxmax(), cot]!r}. Dừng, không tổng hợp.")
    df[cot] = so
df["Tháng"] = pd.to_datetime(df["Ngày"], format="%d/%m/%Y").dt.strftime("%m/%Y")
print(f"Đọc {len(df)} dòng, tổng doanh thu {tien(df['Doanh thu'].sum())} đồng")

trong = df["Chi nhánh"].isna()
print(f"Ô trống ở cột Chi nhánh: {trong.sum()} dòng, "
      f"{tien(df.loc[trong, 'Doanh thu'].sum())} đồng")
df["Chi nhánh"] = df["Chi nhánh"].fillna(CHUA_RO)

# --- 2. groupby: nhóm, cộng, đếm -------------------------------------------
tt = df.groupby("Chi nhánh").agg(so_don=("Mã đơn", "count"),
                                 doanh_thu=("Doanh thu", "sum"))
tt["tb_don"] = tt["doanh_thu"] / tt["so_don"]
print("groupby theo Chi nhánh (số đơn, doanh thu, trung bình mỗi đơn):")
for cn, r in tt.sort_values("doanh_thu", ascending=False).iterrows():
    print(f"  {cn:<10}{int(r.so_don):>4} đơn {tien(r.doanh_thu):>14} đ"
          f"{tien(r.tb_don):>12} đ/đơn")

# --- 3. pivot_table: chi nhánh x nhóm hàng ----------------------------------
bang = pd.pivot_table(df, index="Chi nhánh", columns="Nhóm hàng",
                      values="Doanh thu", aggfunc="sum", fill_value=0,
                      margins=True, margins_name="Tổng")
so_don = pd.pivot_table(df, index="Chi nhánh", columns="Nhóm hàng",
                        values="Mã đơn", aggfunc="count", fill_value=0,
                        margins=True, margins_name="Tổng")
thang = pd.pivot_table(df, index="Tháng", columns="Chi nhánh",
                       values="Doanh thu", aggfunc="sum", fill_value=0,
                       margins=True, margins_name="Tổng")
lon = bang.loc["Tổng", "Tổng"]
ok = lon == df["Doanh thu"].sum() and so_don.loc["Tổng", "Tổng"] == len(df)
print(f"Pivot {bang.shape[0] - 1} chi nhánh x {bang.shape[1] - 1} nhóm hàng,"
      f" tổng ô góc {tien(lon)} đ")
print(f"  khớp dữ liệu gốc: {ok}")
cach_khac = (df.groupby(["Chi nhánh", "Nhóm hàng"])["Doanh thu"].sum()
             .unstack(fill_value=0))
giong = cach_khac.equals(bang.drop(index="Tổng", columns="Tổng"))
print(f"groupby + unstack ra cùng kết quả với pivot_table: {giong}")

# --- 4. Phần trăm -----------------------------------------------------------
co_cau = bang.div(bang["Tổng"], axis=0) * 100          # % trong từng chi nhánh
ti_trong = bang["Tổng"] / lon * 100                     # % trên cả công ty
top = ti_trong.drop("Tổng").sort_values(ascending=False)
pct = lambda x: f"{x:.1f}%".replace(".", ",")
print(f"Chi nhánh lớn nhất: {top.index[0]}, {pct(top.iloc[0])} doanh thu")
nhom_top = co_cau.drop(index="Tổng", columns="Tổng").idxmax(axis=1)
for cn, nhom in nhom_top.items():
    print(f"  {cn:<10}nhóm nhiều nhất: {nhom} ({pct(co_cau.loc[cn, nhom])})")

# --- 5. Ghi Excel -----------------------------------------------------------
with pd.ExcelWriter(RA, engine="openpyxl") as xw:
    bang.to_excel(xw, sheet_name="Doanh thu")
    so_don.to_excel(xw, sheet_name="Số đơn")
    co_cau.round(1).to_excel(xw, sheet_name="Cơ cấu %")
    thang.to_excel(xw, sheet_name="Theo tháng")
    from openpyxl.styles import Font, PatternFill
    for ws in xw.book.worksheets:
        ws.freeze_panes = "B2"
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="1F6F54")
        for c in ws[ws.max_row]:
            c.font = Font(bold=True)
        ws.column_dimensions["A"].width = 14
        for col in "BCDEFG":
            ws.column_dimensions[col].width = 16
        dinh_dang = '0.0"%"' if ws.title == "Cơ cấu %" else "#,##0"
        for hang in ws.iter_rows(min_row=2, min_col=2):
            for c in hang:
                c.number_format = dinh_dang
print(f"Đã ghi {RA}: 4 sheet")
print("  (Doanh thu, Số đơn, Cơ cấu %, Theo tháng)")
