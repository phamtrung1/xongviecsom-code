"""Thử đọc một phiếu lương mà không nhập mật khẩu: pypdf sẽ từ chối."""
import sys
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import FileNotDecryptedError

file_pdf = sorted(Path("phieu_luong_T11").glob("*.pdf"))[0]
doc = PdfReader(file_pdf)
print(f"Mở {file_pdf.name}: đã mã hóa = {doc.is_encrypted}")
try:
    chu = doc.pages[0].extract_text()
except FileNotDecryptedError as loi:
    print("Lỗi:", type(loi).__name__)
    print("Chưa có mật khẩu nên không đọc được nội dung.")
    sys.exit(1)
print(chu)
