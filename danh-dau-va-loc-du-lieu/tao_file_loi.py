"""Giả lập sự cố: ai đó đổi tên cột "Đơn giá" thành "Giá" trong file đơn hàng."""
import pandas as pd

df = pd.read_csv("du_lieu/don_hang_T10_2026.csv", dtype=str,
                 keep_default_na=False, encoding="utf-8-sig")
df.rename(columns={"Đơn giá": "Giá"}).to_csv(
    "du_lieu/don_hang_T10_doi_ten_cot.csv", index=False,
    encoding="utf-8-sig")
print("Đã tạo du_lieu/don_hang_T10_doi_ten_cot.csv")
print("Cột 'Đơn giá' đã bị đổi tên thành 'Giá'")
