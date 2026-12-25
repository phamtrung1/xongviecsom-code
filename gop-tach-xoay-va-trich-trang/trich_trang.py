"""TRÍCH: lấy ra một số trang thành file mới.

  python trich_trang.py "1-3, 7"           theo chuỗi trang, giống hộp thoại in
  python trich_trang.py --tim "từ khóa"    mọi trang có chứa từ khóa
Chỉ tìm được chữ nếu PDF có lớp chữ; bản scan dạng ảnh cần OCR trước.
"""
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter

from pdf_chung import bo_dau, chu_chuan, doc_chuoi_trang, rut_gon

NGUON = Path("ket_qua/ho_so_thanh_toan_T11.pdf")
reader = PdfReader(NGUON)
tong = len(reader.pages)

if sys.argv[1] == "--tim":
    tu_khoa = sys.argv[2]
    can_tim = chu_chuan(tu_khoa)
    trang = [i for i, t in enumerate(reader.pages, start=1)
             if can_tim in chu_chuan(t.extract_text())]
    file_ra = Path(f"ket_qua/trich_{bo_dau(tu_khoa)[:24]}.pdf")
    print(f"Tìm “{tu_khoa}” trong {tong} trang của {NGUON.name}")
else:
    try:
        trang = doc_chuoi_trang(sys.argv[1], tong)
    except ValueError as loi:
        sys.exit(f"Không trích được: {loi}")
    file_ra = Path(f"ket_qua/trich_{bo_dau(sys.argv[1])}.pdf")
    print(f"Trích chuỗi trang “{sys.argv[1]}” từ {NGUON.name} ({tong} trang)")

if not trang:
    sys.exit("Không có trang nào khớp, không tạo file.")
moi = PdfWriter()
for so in trang:
    moi.add_page(reader.pages[so - 1])
moi.write(file_ra)
print(f"  Trang lấy ra: {rut_gon(trang)}")
print(f"  -> {file_ra} ({len(trang)} trang)")
