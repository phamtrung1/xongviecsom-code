"""Giả lập lỗi hay gặp: cột Doanh thu bị lưu thành chữ có dấu chấm và chữ 'đ'
(ví dụ '1.250.000 đ'), như khi copy từ báo cáo hoặc phần mềm bán hàng."""
import pandas as pd

df = pd.read_csv("du_lieu/don_hang_Q3_2026.csv", dtype=str)
df["Doanh thu"] = df["Doanh thu"].astype(int).map(
    lambda x: f"{x:,}".replace(",", ".") + " đ")
df.to_csv("du_lieu/don_hang_doanh_thu_dang_chu.csv", index=False,
          encoding="utf-8-sig")
print("Đã tạo du_lieu/don_hang_doanh_thu_dang_chu.csv")
print(f"  Dòng đầu, cột Doanh thu: {df['Doanh thu'].iloc[0]!r}")
