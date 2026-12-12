"""Phiên bản đầu tiên: chạy tay thì được, giao cho lịch chạy thì hỏng."""
import pandas as pd

df = pd.read_csv("nguon/don_hang_2026-12-01.csv", encoding="utf-8-sig")
tom_tat = df.groupby("Kênh")["Thành tiền"].sum()
tom_tat.to_excel("bao_cao_hom_nay.xlsx")
print(f"Đã đọc {len(df)} đơn, ghi bao_cao_hom_nay.xlsx")
