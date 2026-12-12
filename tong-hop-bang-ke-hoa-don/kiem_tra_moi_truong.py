"""Kiểm tra máy đã có đủ Python, pandas, openpyxl chưa."""
import sys

import openpyxl
import pandas

print(f"Python   {sys.version_info.major}.{sys.version_info.minor}")
print(f"pandas   {pandas.__version__}")
print(f"openpyxl {openpyxl.__version__}")
print("Đọc XML bằng thư viện có sẵn của Python (xml.etree).")
print("Đủ thư viện, sẵn sàng chạy!")
