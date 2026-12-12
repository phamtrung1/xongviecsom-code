"""Ghép thẳng hai bảng, không làm sạch gì, để xem vấn đề nằm ở đâu."""
import pandas as pd

dm = pd.read_excel("du_lieu/danh_muc_hang_hoa.xlsx")
xk = pd.read_excel("du_lieu/xuat_kho_T11_2026.xlsx")
print(f"Danh mục: {len(dm)} dòng · Xuất kho: {len(xk)} dòng")
o_dau = dm["Mã hàng"].iloc[0]
print(f"Ô đầu cột Mã hàng của danh mục (trong file là chữ '01001'): "
      f"{o_dau} ({type(o_dau).__name__})")

# 1) Ô Mã hàng trong file xuất kho thật ra chứa gì?
kieu = xk["Mã hàng"].map(lambda v: "số" if isinstance(v, (int, float))
                         else "chữ có dấu cách" if v != v.strip() else "chữ")
print("Cột Mã hàng của file xuất kho:")
for k, n in kieu.value_counts().items():
    vi_du = xk.loc[kieu == k, "Mã hàng"].iloc[0]
    print(f"  {n:>4} ô {k:<16} ví dụ: {vi_du!r}")
thu_tu = {"chữ": 0, "số": 1, "chữ có dấu cách": 2}
mau = (xk.assign(**{"Kiểu ô": kieu}).groupby("Kiểu ô").head(2)
       .sort_values("Kiểu ô", key=lambda s: s.map(thu_tu), kind="stable"))
mau = mau.assign(**{"Mã hàng": "[" + mau["Mã hàng"].astype(str) + "]"})
mau["Ngày xuất"] = mau["Ngày xuất"].dt.strftime("%d/%m/%Y")
mau.to_csv("mau_tho.csv", index=False)                 # bảng cho video

# 2) Làm như VLOOKUP: mỗi mã lấy dòng ĐẦU TIÊN trong danh mục
dau_tien = dm.drop_duplicates("Mã hàng", keep="first").set_index("Mã hàng")
gia = xk["Mã hàng"].map(dau_tien["Đơn giá"])
print(f"Kiểu VLOOKUP: {gia.isna().sum()} dòng không tìm thấy (#N/A)")

# 3) merge thẳng: mặc định là inner, dòng không khớp biến mất
inner = xk.merge(dm, on="Mã hàng")
print(f"merge mặc định (inner): còn {len(inner)}/{len(xk)} dòng")

# 4) merge giữ đủ dòng bên trái, nhưng danh mục có mã trùng
left = xk.merge(dm, on="Mã hàng", how="left")
print(f"merge how='left': {len(xk)} dòng thành {len(left)} dòng "
      f"(thừa {len(left) - len(xk)})")
trung = dm[dm.duplicated("Mã hàng", keep=False)]
print(f"Lý do: {trung['Mã hàng'].nunique()} mã xuất hiện 2 lần trong danh mục")

# 5) Tham số validate bắt lỗi này ngay khi ghép
try:
    xk.merge(dm, on="Mã hàng", how="left", validate="many_to_one")
except pd.errors.MergeError as loi:
    print("validate='many_to_one' chặn lại, báo lỗi MergeError:")
    print(f"  {str(loi).splitlines()[0]}")
