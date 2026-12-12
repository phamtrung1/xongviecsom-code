"""Thử đưa vào một file bị đổi tên cột: hàm phải dừng và nói rõ lý do."""
import sys

import cong_cu_excel as cc

with open("du_lieu/doanh_thu.csv", encoding="utf-8") as f:
    noi_dung = f.read().replace("Doanh thu", "Doanh số", 1)
with open("du_lieu/doanh_thu_doi_ten.csv", "w", encoding="utf-8") as f:
    f.write(noi_dung)

try:
    cc.doc_bang("du_lieu/doanh_thu_doi_ten.csv", ["Chi nhánh", "Doanh thu"])
except ValueError as loi:
    print("LỖI:", loi)
    print("Dừng lại, không tính tiếp trên file sai cột.")
    sys.exit(1)
