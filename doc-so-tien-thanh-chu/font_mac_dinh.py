"""Thử in tiếng Việt bằng phông có sẵn của PDF (Helvetica): sẽ báo lỗi."""
import sys
import textwrap

from fpdf import FPDF
from fpdf.errors import FPDFUnicodeEncodingException

pdf = FPDF(orientation="L", format=(148, 210))       # A5 nằm ngang
pdf.add_page()
pdf.set_font("Helvetica", "B", 22)                  # phông lõi, chỉ có Latin-1
try:
    pdf.cell(0, 14, "PHIẾU CHI")
except FPDFUnicodeEncodingException as loi:
    print("Lỗi:", type(loi).__name__)
    print(textwrap.fill(str(loi), 72))
    sys.exit(1)
pdf.output("thu_helvetica.pdf")
