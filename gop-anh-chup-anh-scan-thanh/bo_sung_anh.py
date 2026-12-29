"""Giả lập việc chụp lại ảnh bị hỏng trong hồ sơ HS-07 rồi chép đè vào thư mục."""
import random
from pathlib import Path

from PIL import Image

from tao_du_lieu import DIEN_THOAI, anh_chup, luu_anh_chup, to_giay

random.seed(112)
p = Path("ho_so_scan/HS-07_tiep-khach/IMG_20261208_121555.jpg")
truoc = p.stat().st_size
nhieu = Image.effect_noise(DIEN_THOAI, 40).convert("RGB")
luu_anh_chup(anh_chup(to_giay("Danh sách khách", "DS KHÁCH", "Nhà hàng Bến Sông"),
                      nhieu), p, 0)
with Image.open(p) as im:
    im.load()
    print(f"Chép đè ảnh chụp lại: {p.name}")
    kb = lambda n: f"{n / 1024:,.0f}".replace(",", ".")
    print(f"  {kb(truoc)} KB (hỏng) -> {kb(p.stat().st_size)} KB, "
          f"mở được, {im.width}x{im.height}")
