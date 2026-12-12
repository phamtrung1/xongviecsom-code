"""Bẫy ngày tháng: sao kê ghi dd/mm/yyyy, pandas mặc định hiểu mm/dd."""
import pandas as pd

mau = pd.Series(["03/10/2026", "05/10/2026", "06/10/2026"])
sai = pd.to_datetime(mau)                       # không nói định dạng
dung = pd.to_datetime(mau, format="%d/%m/%Y")   # nói rõ ngày trước
print("Chuỗi gốc     Mặc định       Có định dạng")
for g, a, b in zip(mau, sai, dung):
    print(f"{g}    {a:%d/%m/%Y}     {b:%d/%m/%Y}")
try:
    pd.to_datetime(pd.Series(["03/10/2026", "14/10/2026"]))
except ValueError as e:
    print("Gặp ngày 14/10/2026 thì báo lỗi:")
    print("  " + str(e).split(". ")[0])
