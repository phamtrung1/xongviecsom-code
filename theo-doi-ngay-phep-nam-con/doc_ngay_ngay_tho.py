"""Lỗi hay gặp: đọc cột ngày dạng chữ dd/mm/yyyy mà không nói định dạng."""
import sys

import pandas as pd

don = pd.read_csv("du_lieu/don_nghi_phep.csv", encoding="utf-8-sig")
mau = don["Từ ngày"].drop_duplicates().head(2)
print("Hai ngày đầu trong file:", ", ".join(mau))
thu = pd.to_datetime(mau)                       # để pandas tự đoán
print("pandas tự đoán thành:   ", ", ".join(f"{d:%d/%m/%Y}" for d in thu))
print("Đọc cả cột...")
try:
    don["Từ ngày"] = pd.to_datetime(don["Từ ngày"])
except ValueError as loi:
    print("ValueError:", str(loi).split(". ")[0])
    sys.exit(1)
