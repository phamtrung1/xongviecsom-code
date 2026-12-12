"""Giả lập file xuất lại từ một phần mềm nhân sự khác: tên cột bị đổi
("Ngày kết thúc" thành "Ngày hết hạn") và không có cột Trạng thái."""
import pandas as pd

bang = pd.read_excel("du_lieu/danh_sach_hop_dong.xlsx", dtype=object)
bang = bang.drop(columns=["Trạng thái"]).rename(
    columns={"Ngày kết thúc": "Ngày hết hạn"})
bang.to_excel("du_lieu/hop_dong_xuat_lai.xlsx", index=False)
print("Đã tạo du_lieu/hop_dong_xuat_lai.xlsx (giả lập file xuất lại):")
print("  đổi tên cột 'Ngày kết thúc' -> 'Ngày hết hạn'")
print("  bỏ cột 'Trạng thái'")
