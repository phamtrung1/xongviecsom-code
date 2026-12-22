"""Kiểm tra máy đã có đủ Python, pandas, openpyxl chưa."""
import sys

import openpyxl
import pandas

print(f"Python   {sys.version_info.major}.{sys.version_info.minor}")
print(f"pandas   {pandas.__version__}")
print(f"openpyxl {openpyxl.__version__}")
print("Báo cáo HTML chỉ cần thêm thư viện chuẩn của Python.")
