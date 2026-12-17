"""Xem bảng công việc y nguyên như pandas đọc, trước khi làm sạch."""
import pandas as pd

bang = pd.read_excel("cong_viec.xlsx")
print(f"cong_viec.xlsx: {len(bang)} dòng, cột: {', '.join(bang.columns)}")
print("Mã    Số ngày   Làm sau việc    % xong")
for _, r in bang.head(10).iterrows():
    truoc = "" if pd.isna(r["Làm sau việc"]) else r["Làm sau việc"]
    print(f"{r['Mã']!r:<7}{r['Số ngày']!r:<10}{truoc!r:<16}{r['% xong']!r}")
print("Kiểu dữ liệu cột Số ngày:", bang["Số ngày"].dtype)
