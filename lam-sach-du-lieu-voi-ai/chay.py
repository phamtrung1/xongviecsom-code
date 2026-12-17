"""Chạy một bản code làm sạch và ghi kết quả ra CSV.
Cách dùng: python chay.py lam_sach      (hoặc lam_sach_nhap)"""
import importlib
import sys

import pandas as pd

ten = sys.argv[1] if len(sys.argv) > 1 else "lam_sach"
m = importlib.import_module(ten)
tho = pd.read_csv("khach_hang_tho.csv", dtype=str, keep_default_na=False)
sach, bo, can_xem, nhat_ky = m.lam_sach(tho)

sach.to_csv(f"{ten}_sach.csv", index=False)
can_xem.to_csv(f"{ten}_can_xem.csv", index=False)
bo.to_csv(f"{ten}_bo_trung.csv", index=False)
if len(nhat_ky):
    nhat_ky.to_csv(f"{ten}_nhat_ky.csv", index=False)

print(f"CHẠY {ten}.py với khach_hang_tho.csv")
print(f"  Dòng đầu vào:        {len(tho):>4}")
print(f"  Bảng sạch:           {len(sach):>4}")
print(f"  Bỏ vì trùng:         {len(bo):>4}")
print(f"  Cần xem:             {len(can_xem):>4}")
if len(can_xem):
    for ly_do, n in can_xem["Lý do"].value_counts().items():
        print(f"    - {ly_do:<34}{n:>4}")
if len(nhat_ky):
    print(f"  Ô đã sửa (nhật ký):  {len(nhat_ky):>4}")
    for qt, n in nhat_ky["Quy tắc"].value_counts().sort_index().items():
        print(f"    - {qt}{n:>8} ô")
print("Không có lỗi nào khi chạy.")
