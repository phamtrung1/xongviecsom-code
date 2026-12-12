"""Thử từng hàm làm sạch với vài ô 'khó' trước khi chạy trên cả 24 file."""
import re

import pandas as pd

from lam_sach import TEN_COT, doc_chi_nhanh, doc_ngay, doc_so, khoa

print("1) Tên cột -> khóa -> tên chuẩn")
for chu in ["Doanh Thu (VNĐ)", "doanh_thu", "Thành tiền"]:
    print(f'   "{chu}"'.ljust(22) + f'-> "{khoa(chu)}"'.ljust(16)
          + f"-> {TEN_COT[khoa(chu)]}")

print("2) Tên chi nhánh -> tên thống nhất")
for chu in ["TP. Hồ Chí Minh", "Sài Gòn", "tp hcm"]:
    print(f'   "{chu}"'.ljust(22) + f'-> "{khoa(chu)}"'.ljust(20)
          + f"-> {doc_chi_nhanh(chu)}")

print("3) Số tiền -> số nguyên")
for o in ["1.250.000", "1,250,000", "1.250.000 đ", 1250000.0]:
    nhan = f'"{o}"' if isinstance(o, str) else f"{o} (ô số)"
    print(f"   {nhan:<19}-> {doc_so(o)}")
sai = int(re.sub(r"\D", "", str(1250000.0)))     # cách làm SAI để so sánh
print(f"   Nếu xóa dấu chấm cả ô số 1250000.0 -> {sai} (SAI, gấp 10 lần)")

print('4) Ô ngày "05/01/2026" (người nhập muốn: ngày 5 tháng 1)')
cach_doc = {"pandas tự đoán": pd.to_datetime("05/01/2026"),
            "dayfirst=True": pd.to_datetime("05/01/2026", dayfirst=True),
            "hàm doc_ngay": doc_ngay("05/01/2026")}
for ten, ngay in cach_doc.items():
    ket_luan = "" if ngay.day == 5 else "  <- SAI mà không báo lỗi"
    print(f"   {ten:<16}-> ngày {ngay.day} tháng {ngay.month}{ket_luan}")
