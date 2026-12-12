"""Mở lại PDF bằng pypdf để chắc chắn chữ tiếng Việt nằm đúng trong file."""
from pathlib import Path

from pypdf import PdfReader

cac_file = sorted(Path("phieu_chi_pdf").glob("*.pdf"))
gop = PdfReader("in_mot_lan.pdf")
print(f"{len(cac_file)} file PDF riêng, file gộp có {len(gop.pages)} trang")
chu = PdfReader(cac_file[0]).pages[0].extract_text()
print(f"Chữ đọc lại từ {cac_file[0].name}:")
for dong in chu.splitlines():
    if dong.startswith(("CÔNG TY", "PHIẾU", "Ngày", "Số tiền", "Bằng chữ")):
        print("  " + dong)
