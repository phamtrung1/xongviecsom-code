"""Bước 1: xem nhanh dữ liệu trước khi lọc, giống như bấm mở nút lọc
của một cột để xem trong cột có những giá trị nào."""
import pandas as pd

from doc_du_lieu import FILE, doc_bang, so

tho = pd.read_excel(FILE)
print(f"Đọc {FILE}")
print(f"  {len(tho)} dòng x {len(tho.columns)} cột")
print(f"  Từ {tho['Ngày'].min():%d/%m/%Y} đến {tho['Ngày'].max():%d/%m/%Y}")
print(f"  Kiểu cột Ngày: {tho['Ngày'].dtype}, "
      f"cột Số tiền: {tho['Số tiền'].dtype}")


def liet_ke(cot):
    for gia_tri, n in cot.value_counts(dropna=False).items():
        ten = "(trống)" if pd.isna(gia_tri) else f"'{gia_tri}'"
        print(f"    {ten:<16}{n:>4} dòng")


print("Cột Phòng ban, dữ liệu gốc:")
liet_ke(tho["Phòng ban"])

df = doc_bang()
print("Sau khi bỏ dấu cách thừa và viết hoa chữ đầu:")
liet_ke(df["Phòng ban"])

# 6 dòng đầu cho bảng minh họa trong video
dau = df.head(6).copy()
dau["Ngày"] = dau["Ngày"].dt.strftime("%d/%m/%Y")
dau["Số tiền"] = dau["Số tiền"].map(so)
dau[["Số phiếu", "Ngày", "Phòng ban", "Nhân viên", "Loại chi phí",
     "Số tiền", "Trạng thái"]].to_csv("du_lieu_dau.csv", index=False)
