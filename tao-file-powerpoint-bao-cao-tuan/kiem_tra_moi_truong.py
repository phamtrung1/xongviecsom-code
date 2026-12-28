"""Kiểm tra máy đã có đủ Python, pandas, openpyxl, Pillow chưa."""
import sys

import openpyxl
import pandas
import PIL

print(f"Python   {sys.version_info.major}.{sys.version_info.minor}")
print(f"pandas   {pandas.__version__}")
print(f"openpyxl {openpyxl.__version__}")
print(f"Pillow   {PIL.__version__}")
print("Đủ thư viện, sẵn sàng chạy!")
