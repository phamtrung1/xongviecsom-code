"""In phiên bản Python và các thư viện dùng trong video."""
import sys
from importlib.metadata import version

print(f"Python {sys.version.split()[0]}")
for goi in ("pandas", "openpyxl", "fpdf2", "pypdf", "pillow"):
    print(f"{goi:<9} {version(goi)}")
