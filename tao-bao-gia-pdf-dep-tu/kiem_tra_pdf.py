"""Mở lại các file PDF bằng pypdf: đếm trang, đối chiếu tổng tiền, đọc chữ."""
import re
from pathlib import Path

from openpyxl import load_workbook
from pypdf import PdfReader

ws = load_workbook("so_bao_gia.xlsx")["Sổ báo giá"]
so_sach = {d[0]: d[8] for d in ws.iter_rows(min_row=2, values_only=True)
           if d[8] is not None}

files = sorted(Path("bao_gia_pdf").glob("*.pdf"))
tong_trang, khop, nhieu_trang = 0, 0, []
for f in files:
    doc = PdfReader(f)
    tong_trang += len(doc.pages)
    if len(doc.pages) > 1:
        nhieu_trang.append(f"{f.stem} ({len(doc.pages)} trang)")
    chu = "\n".join(p.extract_text() for p in doc.pages)
    tim = re.search(r"TỔNG CỘNG\s*([\d.]+) đ", chu)
    khop += bool(tim) and int(tim.group(1).replace(".", "")) == so_sach[f.stem]

print(f"{len(files)} file PDF, tổng cộng {tong_trang} trang")
print(f"Báo giá nhiều trang: {', '.join(nhieu_trang) or 'không có'}")
print(f"Số tổng cộng in trong PDF khớp sổ theo dõi: {khop}/{len(files)}")
doc = PdfReader("bao_gia_pdf/BG-007.pdf")
phong = sorted({str(ft.get_object()["/BaseFont"]).split("+")[-1]
                for p in doc.pages for ft in p["/Resources"]["/Font"].values()})
print(f"Phông nhúng trong BG-007.pdf: {', '.join(phong)}")
dong = doc.pages[-1].extract_text().splitlines()
print("Chữ đọc lại từ trang cuối của BG-007.pdf:")
for d in map(str.strip, dong):
    if re.match(r"(Tạm tính|Chiết khấu|Phí giao|TỔNG|- Báo giá)", d):
        print(f"  {d[:74]}")
    elif "Trang" in d:
        print(f"  … {d[d.index('Trang'):]}")

import fpdf, openpyxl, pypdf, sys  # noqa: E401,E402
print(f"Python {sys.version.split()[0]} · fpdf2 {fpdf.__version__} · "
      f"pypdf {pypdf.__version__} · openpyxl {openpyxl.__version__}")
