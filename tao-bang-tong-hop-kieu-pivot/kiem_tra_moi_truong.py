"""In phiên bản Python, pandas, openpyxl đang dùng để đối chiếu."""
import platform

import openpyxl
import pandas as pd

print(f"Python   {platform.python_version()}")
print(f"pandas   {pd.__version__}")
print(f"openpyxl {openpyxl.__version__}")
