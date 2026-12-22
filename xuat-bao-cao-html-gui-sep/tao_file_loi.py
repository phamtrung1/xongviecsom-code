"""Tạo file Excel 'tháng sau': có thêm một nhân viên mới chưa có mục tiêu."""
import pandas as pd

file = pd.read_excel("du_lieu/ban_hang_T10_T11_2026.xlsx", sheet_name=None)
don = file["Đơn hàng"]
moi = don.iloc[-1].copy()
moi["Mã đơn"] = "BA9999"
moi["Nhân viên"] = "Vũ Anh Tuấn"
don = pd.concat([don, moi.to_frame().T], ignore_index=True)

with pd.ExcelWriter("du_lieu/ban_hang_T11_loi.xlsx") as ghi:
    don.to_excel(ghi, sheet_name="Đơn hàng", index=False)
    file["Mục tiêu"].to_excel(ghi, sheet_name="Mục tiêu", index=False)
print("Đã tạo du_lieu/ban_hang_T11_loi.xlsx: thêm 1 đơn của Vũ Anh Tuấn,")
print("người này chưa có dòng nào trong sheet Mục tiêu.")
