"""Giả lập lỗi hay gặp: file đơn hàng được mở và lưu lại bằng một phần mềm
định dạng cột tiền kiểu "1.250.000 đ", nên cột số biến thành chữ."""
import pandas as pd

df = pd.read_csv("du_lieu/don_hang_T11_2026.csv", dtype=str,
                 encoding="utf-8-sig", keep_default_na=False)
for cot in ["Tiền hàng", "Giảm giá", "Phí vận chuyển"]:
    df[cot] = df[cot].astype(int).map(lambda x: f"{x:,}".replace(",", ".") + " đ")
df.to_csv("du_lieu/don_hang_T11_luu_lai.csv", index=False, encoding="utf-8-sig")
dong = df.iloc[0]
print("Đã tạo du_lieu/don_hang_T11_luu_lai.csv (giả lập lỗi)")
print(f"  Dòng đầu: {dong['Mã đơn']}, tiền hàng '{dong['Tiền hàng']}', "
      f"giảm giá '{dong['Giảm giá']}'")
