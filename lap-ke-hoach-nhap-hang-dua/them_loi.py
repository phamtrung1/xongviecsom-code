"""Mô phỏng lỗi hay gặp: sản phẩm mới thêm vào mà chưa ghi ngày giao hàng."""
import csv

with open("san_pham.csv", "a", newline="", encoding="utf-8") as f:
    csv.writer(f).writerow(["SP-13", "Thớt gỗ tre", 40, 0, "", 24, 45000])
print("Đã thêm SP-13 vào san_pham.csv, ô ngày giao hàng để trống.")
