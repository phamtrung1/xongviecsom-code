"""Giả lập sổ chi bị nhập sai: một phòng ban ghi tên lạ, vài ô số tiền viết
tắt, một ngày viết kiểu năm-tháng-ngày. Chỉ để thử xem script có dừng đúng."""
import pandas as pd

df = pd.read_csv("du_lieu/thuc_hien_2026.csv", dtype=str,
                 encoding="utf-8-sig")
kd = df.index[df["Phòng"] == "Kinh doanh"][:3]
df.loc[kd, "Phòng"] = "Kinh doanh miền Bắc"
df.loc[df.index[10], "Số tiền"] = "1,2tr"
df.loc[df.index[11], "Số tiền"] = "850k"
df.loc[df.index[20], "Ngày"] = "2026-03-05"
df.to_csv("du_lieu/thuc_hien_loi.csv", index=False, encoding="utf-8-sig")
print(f"Đã tạo du_lieu/thuc_hien_loi.csv ({len(df)} dòng)")
print(f"  {len(kd)} dòng đổi tên phòng thành 'Kinh doanh miền Bắc'")
print("  2 ô số tiền viết tắt: '1,2tr', '850k'")
print("  1 ô ngày viết kiểu năm-tháng-ngày: '2026-03-05'")
