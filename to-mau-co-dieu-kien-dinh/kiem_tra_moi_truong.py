"""Kiểm tra máy đã có Python, pandas, openpyxl chưa."""
import sys

import openpyxl
import pandas

print(f"Python   {sys.version_info.major}.{sys.version_info.minor}")
print(f"pandas   {pandas.__version__}")
print(f"openpyxl {openpyxl.__version__}")
print("Đủ thư viện, sẵn sàng định dạng file!")
