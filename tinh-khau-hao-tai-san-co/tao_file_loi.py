"""Giả lập file danh sách tài sản bị nhập sai tay, để xem script từ chối."""
import pandas as pd

bang = pd.read_csv("du_lieu/ds_tai_san_2026.csv", dtype=str, encoding="utf-8-sig")
bang.loc[3, "Nguyên giá (đồng)"] = "khoảng 90 triệu"
bang.loc[7, "Ngày đưa vào sử dụng"] = "2023-03-18"
bang.loc[11, "Thời gian khấu hao (năm)"] = "0"
bang.loc[15, "Mã TS"] = bang.loc[14, "Mã TS"]
bang.to_csv("du_lieu/ds_tai_san_loi.csv", index=False, encoding="utf-8-sig")
print("Đã tạo du_lieu/ds_tai_san_loi.csv với 4 chỗ nhập sai:")
print(f"  dòng 5: nguyên giá ghi chữ '{bang.loc[3, 'Nguyên giá (đồng)']}'")
print(f"  dòng 9: ngày kiểu '{bang.loc[7, 'Ngày đưa vào sử dụng']}'")
print("  dòng 13: thời gian khấu hao bằng 0 năm")
print(f"  dòng 17: mã {bang.loc[15, 'Mã TS']} trùng với dòng 16")
