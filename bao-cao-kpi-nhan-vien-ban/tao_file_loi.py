"""Giả lập lỗi hay gặp: file chỉ tiêu bị dán trùng một dòng khi sửa chỉ tiêu
giữa tháng (dòng cũ chưa xóa), rồi lưu thành file mới."""
import pandas as pd

ct = pd.read_excel("du_lieu/chi_tieu_T11_2026.xlsx", dtype={"Mã NV": str})
dong = ct[ct["Mã NV"] == "NV012"].copy()
dong["Chỉ tiêu doanh số"] = dong["Chỉ tiêu doanh số"] - 100_000_000
loi = pd.concat([ct, dong], ignore_index=True)
loi.to_excel("du_lieu/chi_tieu_T11_sua_lai.xlsx", index=False)
print(f"Đã tạo chi_tieu_T11_sua_lai.xlsx: {len(loi)} dòng cho {len(ct)} người")
print("  NV012 có 2 dòng: chỉ tiêu cũ và chỉ tiêu mới, dòng cũ chưa xóa")
