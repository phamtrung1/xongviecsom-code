"""Cách gộp "nhanh" chỉ với Pillow: sorted() rồi save_all. Chạy để thấy vấn đề."""
import sys
from pathlib import Path

from PIL import Image
from pypdf import PdfReader

thu_muc = Path(sys.argv[1])
files = sorted(p for p in thu_muc.iterdir() if p.suffix.lower() in (".jpg", ".png"))
anh = [Image.open(p).convert("RGB") for p in files]
ra = Path(f"gop_nhanh_{thu_muc.name[:5]}.pdf")
anh[0].save(ra, save_all=True, append_images=anh[1:])

# ---- Mở lại file PDF vừa tạo để xem thứ tự trang và khổ giấy thật ----
goc = sum(p.stat().st_size for p in files)
print(f"Gộp nhanh {len(files)} ảnh của {thu_muc.name} -> {ra}")
for i, (p, trang) in enumerate(zip(files, PdfReader(ra).pages), 1):
    w = float(trang.mediabox.width) * 25.4 / 72      # 1 point = 1/72 inch
    h = float(trang.mediabox.height) * 25.4 / 72
    print(f"  trang {i:>2}: {p.name:<26}khổ {w:>5.0f} x {h:<5.0f} mm")
print(f"Ảnh gốc {goc / 1024:,.0f} KB -> PDF {ra.stat().st_size / 1024:,.0f} KB"
      .replace(",", "."))
