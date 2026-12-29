"""Mở lại từng file PDF bằng pypdf và đối chiếu với nhật ký:
số trang, khổ giấy, thứ tự trang (đọc từ chân trang)."""
import csv
import re
from pathlib import Path

from pypdf import PdfReader

from gop_ho_so import HAU_TO_LOI, THU_MUC_PDF, khoa_tu_nhien

with open("nhat_ky_gop.csv", encoding="utf-8-sig") as f:
    nhat_ky = {r["Hồ sơ"]: r for r in csv.DictReader(f)}


def kho_giay(trang):
    w = round(float(trang.mediabox.width) * 25.4 / 72)     # point -> mm
    h = round(float(trang.mediabox.height) * 25.4 / 72)
    return {(210, 297): "dọc", (297, 210): "ngang"}.get((w, h), f"{w}x{h}mm")


tong_file = tong_trang = file_dat = 0
print(f"Kiểm tra {THU_MUC_PDF}/ (mở lại bằng pypdf):")
for f in sorted(THU_MUC_PDF.glob("*.pdf"), key=khoa_tu_nhien):
    doc = PdfReader(f)
    trang = doc.pages
    kho = [kho_giay(t) for t in trang]
    ten_anh = []
    for t in trang:                       # chân trang: "... · trang i/n · tên file"
        m = re.search(r"trang (\d+)/(\d+) · (\S+)", t.extract_text())
        ten_anh.append(m.group(3) if m else "")
    dong = nhat_ky[f.stem.removesuffix(HAU_TO_LOI)]
    dung_so_trang = len(trang) == int(dong["Số trang"])
    dung_thu_tu = ten_anh == sorted(ten_anh, key=lambda s: khoa_tu_nhien(Path(s)))
    toan_a4 = all(k in ("dọc", "ngang") for k in kho)
    dat = dung_so_trang and dung_thu_tu and toan_a4 and all(ten_anh)
    tong_file += 1
    tong_trang += len(trang)
    file_dat += dat
    mo_ta = f"A4 dọc {kho.count('dọc')}" + (f", ngang {kho.count('ngang')}"
                                            if kho.count("ngang") else "")
    print(f"  {f.name:<36}{len(trang):>3} trang  {mo_ta:<18}"
          f"{'đạt' if dat else 'LỆCH'}")
print("Tiêu chí: đúng số trang theo nhật ký, đúng thứ tự tên file, khổ A4")
print(f"Kết quả: {file_dat}/{tong_file} file đạt · tổng {tong_trang} trang")
