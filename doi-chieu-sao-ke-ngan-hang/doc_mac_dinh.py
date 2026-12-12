"""Lỗi hay gặp: đọc sao kê bằng read_csv mặc định rồi cộng tiền."""
import io
import sys

import pandas as pd

df = pd.read_csv("sao_ke_ngan_hang.csv")
print("Kiểu dữ liệu pandas tự đoán:")
for cot in ["Ngày GD", "Ghi nợ", "Ghi có"]:
    print(f"  {cot:<7}: {df[cot].dtype}   ví dụ {df[cot].dropna().iloc[0]}")

# Chỉ lấy 2 dòng phí (số có MỘT dấu chấm): pandas lặng lẽ hiểu là số lẻ
dong = open("sao_ke_ngan_hang.csv", encoding="utf-8").read().splitlines()
phi = pd.read_csv(io.StringIO("\n".join([dong[0]] + [d for d in dong
                                                     if '"PHI ' in d])))
print(f"Chỉ 2 dòng phí: Ghi nợ đọc thành {phi['Ghi nợ'].tolist()}")

tong = df["Ghi có"].sum()                 # cộng chữ = nối chuỗi!
print(f"Tổng Ghi có: {tong[:44]}...")
try:
    df["Ghi có"] = df["Ghi có"].astype("int64")
except ValueError as e:
    print(f"Đổi sang số: ValueError: {e}")
    sys.exit(1)
