"""Xem nhanh mọi file PDF trong du_lieu/: số trang, mật khẩu, trang nằm ngang."""
from pathlib import Path

from pdf_chung import la_trang_ngang, mo_pdf, rut_gon

print(f"{'File':<31}{'Trang':>6}  Ghi chú")
tong_file = tong_trang = 0
for f in sorted(Path("du_lieu").rglob("*.pdf")):
    reader, loi = mo_pdf(f)
    tong_file += 1
    if loi:
        print(f"{f.name:<31}{'?':>6}  {loi}")
        continue
    ngang = [i for i, t in enumerate(reader.pages, 1) if la_trang_ngang(t)]
    ghi_chu = f"nằm ngang: trang {rut_gon(ngang)}" if ngang else ""
    print(f"{f.name:<31}{len(reader.pages):>6}  {ghi_chu}")
    tong_trang += len(reader.pages)
print(f"Tổng: {tong_file} file, {tong_trang} trang đọc được")
