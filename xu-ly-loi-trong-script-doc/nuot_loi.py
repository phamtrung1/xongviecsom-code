"""CÁCH KHÔNG NÊN LÀM: bắt mọi lỗi rồi bỏ qua trong im lặng."""
import csv
import sys

from tien import doc_so_tien

tong = 0
with open(sys.argv[1], encoding="utf-8-sig") as f:
    for dong in csv.DictReader(f):
        try:
            tong += doc_so_tien(dong["Số tiền"])
        except Exception:
            pass                                   # nuốt lỗi: không ai biết
print(f"Tổng công tác phí: {tong:,} đồng".replace(",", "."))
