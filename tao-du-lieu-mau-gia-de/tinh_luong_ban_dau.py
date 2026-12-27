"""Bản viết nhanh: tổng thu nhập theo phòng ban + HĐ sắp hết hạn.

Viết theo giả định "dữ liệu sạch": ô lương là số, không ô nào trống.
"""
import sys

import pandas as pd

df = pd.read_excel(sys.argv[1])
df["Thu nhập"] = df["Lương cơ bản"] + df["Phụ cấp"]
print(df.groupby("Phòng ban")["Thu nhập"].agg(["count", "sum"]))
con = (df["Ngày hết hạn HĐ"] - pd.Timestamp("2026-12-01")).dt.days
print("HĐ hết hạn trong 60 ngày:", con.between(0, 60).sum())
