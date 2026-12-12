"""Lỗi hay gặp: cộng tiền ngay sau khi đọc file CSV xuất từ bảng kê."""
import pandas as pd

ke = pd.read_csv("doi_soat_dvvc_a.csv", encoding="utf-8-sig")
print("Kiểu dữ liệu pandas tự đoán:")
for cot in ["Tiền thu hộ", "Phí vận chuyển", "Phí hoàn", "Thực trả"]:
    print(f"  {cot:<15} {str(ke[cot].dtype):<8} ví dụ: {ke[cot].iloc[2]}")
tong_phi = f"{ke['Phí vận chuyển'].sum():,.0f}".replace(",", ".")
print(f"Tổng phí vận chuyển: {tong_phi} đồng (?)")
print("Thử đổi cột Tiền thu hộ sang số nguyên để cộng:")
print(sum(int(x) for x in ke["Tiền thu hộ"]))
