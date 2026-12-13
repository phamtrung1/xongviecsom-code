"""Lỗi hay gặp: cắt theo dấu cách bằng pandas rồi gán vào đúng 3 cột."""
import pandas as pd

df = pd.read_excel("nhan_vien.xlsx")
cat = df["Họ và tên"].str.split(" ", expand=True)
print(f"Cắt theo dấu cách ra {cat.shape[1]} cột, nhưng mình chỉ đặt tên cho 3 cột")
try:
    df[["Họ", "Tên đệm", "Tên"]] = cat
except ValueError as loi:
    print("ValueError:", loi)
    raise SystemExit(1)
print("Không lỗi")
