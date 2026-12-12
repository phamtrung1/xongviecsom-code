"""Chạy lại đúng hàm của bản 1, nhưng bắt lỗi và in ra bằng tiếng Việt."""
import sys

from doc_loi import in_loi_de_hieu
from tong_hop import tong_hop

try:
    tong_hop(sys.argv[1])
except Exception as loi:
    in_loi_de_hieu(loi)
    sys.exit(1)
