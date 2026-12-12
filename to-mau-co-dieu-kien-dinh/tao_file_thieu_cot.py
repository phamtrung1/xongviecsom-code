"""Giả lập tháng sau: file công nợ bị đổi tên cột 'Quá hạn (ngày)'."""
import pandas as pd

bang = pd.read_excel("cong_no_T11_2026.xlsx")
bang = bang.rename(columns={"Quá hạn (ngày)": "Số ngày trễ"})
bang.to_excel("cong_no_thieu_cot.xlsx", index=False)
print("Đã tạo cong_no_thieu_cot.xlsx: cột 'Quá hạn (ngày)' đổi thành 'Số ngày trễ'")
