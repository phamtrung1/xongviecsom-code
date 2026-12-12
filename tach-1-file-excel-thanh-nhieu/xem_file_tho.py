"""Mở file nguồn ra xem y nguyên trước khi tách."""
import pandas as pd

df = pd.read_excel("don_hang_thang_10.xlsx")
print(f"Kích thước: {len(df)} dòng x {len(df.columns)} cột")
print("Cột:", " | ".join(df.columns[:5]))
print("    ", " | ".join(df.columns[5:]))
print("5 dòng đầu (Mã đơn, Ngày, Chi nhánh, Mã NV, Doanh thu):")
for _, r in df.head(5).iterrows():
    tien = f"{r['Doanh thu']:,}".replace(",", ".")
    print(f"  {r['Mã đơn']}  {r['Ngày']:%d/%m/%Y}  {r['Chi nhánh']:<17}"
          f"{r['Mã NV']:<6}{tien:>10}")
print("Các cách gõ cột Chi nhánh (giá trị, độ dài, số dòng):")
for ten, n in df["Chi nhánh"].value_counts().items():
    print(f"  {ten!r:<22}{len(ten):>3} ký tự{n:>5} dòng")
print(f"Số cách gõ khác nhau: {df['Chi nhánh'].nunique()}")
