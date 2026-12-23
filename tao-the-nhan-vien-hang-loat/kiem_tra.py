"""Mở lại kết quả để kiểm tra, không tin vào lời in ra của script tạo thẻ."""
import platform
from importlib.metadata import version
from pathlib import Path

import pandas as pd
from PIL import Image
from pypdf import PdfReader

import cau_hinh as ch
from doc_qr import doc_qr
from ve_the import O_QR

# 1) File PDF: số trang, khổ giấy, số ảnh thẻ trên từng trang
pdf = PdfReader("the_nhan_vien_A4.pdf")
hop = pdf.pages[0].mediabox
print(f"PDF: {len(pdf.pages)} trang, khổ {float(hop.width) * 25.4 / 72:.0f} x "
      f"{float(hop.height) * 25.4 / 72:.0f} mm")
so_anh = [len(p.images) for p in pdf.pages]
print(f"  Số thẻ trên từng trang: {so_anh}, tổng {sum(so_anh)} thẻ")

# 2) Ảnh PNG: kích thước in thật ở 300 dpi
the = sorted(Path("the_png").glob("*.png"))
w, h = Image.open(the[0]).size
kich_thuoc = f"{w / ch.DPI * 25.4:.1f} x {h / ch.DPI * 25.4:.1f}"
print(f"PNG: {len(the)} file, {w} x {h} px = {kich_thuoc.replace('.', ',')}"
      f" mm ở {ch.DPI} dpi")

# 3) Đọc ngược mã QR trên từng thẻ, so với mã NV trong báo cáo
da_tao = pd.read_excel("bao_cao_tao_the.xlsx", sheet_name="Đã tạo thẻ",
                       dtype=str)
khop, sai = 0, []
for ma in da_tao["Mã NV"]:
    anh = Image.open(f"the_png/{ma}.png")
    x, y = O_QR
    vung = anh.crop((x - 10, y - 10, x + 262, y + 242))
    try:
        doc_duoc = doc_qr(vung)
    except ValueError as e:
        doc_duoc = f"lỗi: {e}"
    if doc_duoc == ch.TIEN_TO_QR + ma:
        khop += 1
    else:
        sai.append((ma, doc_duoc))
print(f"QR: đọc ngược {khop}/{len(da_tao)} thẻ khớp đúng mã NV")
ma0 = da_tao["Mã NV"].iloc[0]
vung0 = Image.open(f"the_png/{ma0}.png").crop((20, 750, 292, 1002))
print(f"  Ví dụ {ma0}: QR chứa '{doc_qr(vung0)}'")
for ma, kq in sai:
    print(f"  SAI {ma}: {kq}")
print(f"Phiên bản: Python {platform.python_version()}")
print("  " + ", ".join(
    f"{t} {version(t)}" for t in ("pandas", "openpyxl", "pillow", "fpdf2",
                                  "pypdf")))
