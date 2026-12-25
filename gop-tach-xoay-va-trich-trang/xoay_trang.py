"""XOAY: dựng lại các trang scan bị nạp lệch.

Tự động: trang nằm ngang trong file toàn khổ dọc -> xoay GOC_MAC_DINH độ.
Thủ công: thêm tham số "số_trang:góc", ví dụ  python xoay_trang.py 17:180
Script không "nhìn" được nội dung: trang lộn ngược vẫn là khổ dọc, nên phải
chỉ định bằng tay sau khi xem qua file.
"""
import sys
from pathlib import Path

from pypdf import PdfWriter

from pdf_chung import la_trang_ngang

NGUON = Path("du_lieu/scan_ho_so_nhan_su.pdf")
FILE_RA = Path("ket_qua/scan_da_xoay.pdf")
GOC_MAC_DINH = 270      # máy scan của phòng luôn nạp lệch về cùng một phía

chi_dinh = {}
for tham_so in sys.argv[1:]:
    so_trang, goc = tham_so.split(":")
    if int(goc) % 90:
        sys.exit(f"Góc {goc} không hợp lệ: chỉ xoay 90, 180 hoặc 270 độ")
    chi_dinh[int(so_trang)] = int(goc)

ban_sao = PdfWriter(clone_from=NGUON)       # làm trên bản sao, file gốc giữ nguyên
da_xoay = []
for i, trang in enumerate(ban_sao.pages, start=1):
    if i in chi_dinh:
        goc, ly_do = chi_dinh[i], "chỉ định tay"
    elif la_trang_ngang(trang):
        goc, ly_do = GOC_MAC_DINH, "tự phát hiện: nằm ngang"
    else:
        continue
    trang.rotate(goc)
    da_xoay.append((i, goc, ly_do))

FILE_RA.parent.mkdir(exist_ok=True)
ban_sao.write(FILE_RA)
print(f"{NGUON.name}: {len(ban_sao.pages)} trang")
for i, goc, ly_do in da_xoay:
    print(f"  Trang {i:>2}: xoay {goc:>3} độ ({ly_do})")
con_ngang = sum(la_trang_ngang(t) for t in ban_sao.pages)
print(f"Đã xoay {len(da_xoay)} trang -> {FILE_RA}")
print(f"Còn nằm ngang: {con_ngang} trang")
