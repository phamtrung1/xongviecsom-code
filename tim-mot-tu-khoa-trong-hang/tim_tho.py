"""Cách tìm "thô": mở ruột file ra và tìm đúng chuỗi như đã gõ.

Dùng để so sánh với script chính, và để thấy vì sao cách này bỏ sót.
"""
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from pypdf import PdfReader

from doc_file import LOAI, W

TU_KHOA = "Phúc Thịnh"
goc = Path("kho_tai_lieu")


def ruot_file(p):
    """Nội dung thô: các file XML bên trong (docx, xlsx) hoặc byte (pdf)."""
    if p.suffix in (".docx", ".xlsx"):
        with zipfile.ZipFile(p) as z:
            return b"".join(z.read(n) for n in z.namelist())
    return p.read_bytes()


thay, tong = {}, {}
for p in sorted(goc.rglob("*")):
    if p.suffix not in LOAI:
        continue
    loai = LOAI[p.suffix]
    tong[loai] = tong.get(loai, 0) + 1
    try:
        if TU_KHOA.encode("utf-8") in ruot_file(p):
            thay.setdefault(loai, []).append(p.relative_to(goc).as_posix())
    except zipfile.BadZipFile:
        pass

print(f"Cách tìm thô: tìm đúng chuỗi \"{TU_KHOA}\" trong ruột file")
for loai in LOAI.values():
    print(f"  {loai:<6}: {len(thay.get(loai, [])):>2} / {tong[loai]} file")
print(f"  Tổng  : {sum(len(v) for v in thay.values())} file")

# Vì sao Word bị sót? Tìm một đoạn mà chữ bị cắt thành nhiều mẩu (run)
for p in sorted(goc.rglob("*.docx")):
    if p.relative_to(goc).as_posix() in thay.get("Word", []):
        continue
    try:
        with zipfile.ZipFile(p) as z:
            xml = ET.fromstring(z.read("word/document.xml"))
    except zipfile.BadZipFile:
        continue
    for doan in xml.iter(W + "p"):
        manh = [t.text for t in doan.iter(W + "t")]
        if TU_KHOA in "".join(manh):
            print(f"Ví dụ bị sót: {p.relative_to(goc).as_posix()}")
            print("  Word lưu đoạn này thành các mẩu:")
            for m in manh:
                print(f"    [{m}]")
            break
    else:
        continue
    break

# Vì sao PDF bị sót? Giải nén phần nội dung trang 1 ra xem
mau_pdf = sorted(goc.rglob("CV_*.pdf"))[0]
ruot = PdfReader(mau_pdf).pages[0].get_contents().get_data()
lenh_chu = re.search(rb"[^\n]*?T[jJ]", ruot).group()  # lệnh in một dòng
print(f"PDF {mau_pdf.name}, trang 1 sau khi giải nén, một lệnh in chữ:")
print(f"  {str(lenh_chu)[2:62]}…")
print(f"  Có chuỗi \"{TU_KHOA}\" trong đó không? "
      f"{TU_KHOA.encode('utf-8') in ruot}")
Path("tim_tho.json").write_text(json.dumps(
    {k: len(v) for k, v in thay.items()}, ensure_ascii=False))
