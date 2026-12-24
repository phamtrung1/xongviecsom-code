"""Giả lập file tháng sau bị đổi tên cột Ghi chú thành Nội dung trao đổi."""
import pandas as pd

df = pd.read_excel("du_lieu/nhat_ky_cskh_T11_2026.xlsx")
df = df.rename(columns={"Ghi chú": "Nội dung trao đổi"})
df.to_excel("du_lieu/nhat_ky_cskh_T12_2026.xlsx", index=False)
print("Đã tạo du_lieu/nhat_ky_cskh_T12_2026.xlsx")
print(f"Cột: {', '.join(df.columns)}")
