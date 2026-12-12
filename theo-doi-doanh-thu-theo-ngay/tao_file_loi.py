"""Giả lập lỗi hay gặp: file CSV bị mở bằng Excel và lưu lại, cột tiền hàng
thành chữ có dấu chấm ngăn cách và chữ "đ"."""
import pandas as pd

df = pd.read_csv("du_lieu/don_hang.csv", dtype=str, encoding="utf-8-sig")
goc = df["Tiền hàng"].iloc[0]
df["Tiền hàng"] = df["Tiền hàng"].astype(int).map(
    lambda v: f"{v:,}".replace(",", ".") + " đ")
df.to_csv("du_lieu/don_hang_luu_lai.csv", index=False, encoding="utf-8-sig")
print("Đã tạo du_lieu/don_hang_luu_lai.csv (giả lập lỗi)")
print(f"Dòng đầu: tiền hàng '{goc}' đã thành '{df['Tiền hàng'].iloc[0]}'")
