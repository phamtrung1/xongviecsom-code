"""Tạo file lỗi: một số dòng tháng 11 bị để trống cột Nhóm hàng."""
import pandas as pd

bang = pd.read_csv("don_hang.csv")
thang_11 = bang.index[bang["Ngày"].str.contains("/11/2026")]
bang.loc[thang_11[:5], "Nhóm hàng"] = None
bang.to_csv("don_hang_loi.csv", index=False, encoding="utf-8")
print("Đã tạo don_hang_loi.csv: 5 dòng tháng 11 bị bỏ trống Nhóm hàng")
