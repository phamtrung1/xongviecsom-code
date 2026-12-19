"""Thử vẽ chữ tiếng Việt bằng phông mặc định của Pillow và bằng phông
Be Vietnam Pro, ghép hai kết quả vào một ảnh để so sánh."""
import base64
from pathlib import Path

import PIL
from PIL import Image, ImageDraw, ImageFont

CAU = "Báo cáo tuần · Tỷ lệ hủy · Đơn hoàn thành"
mac_dinh = ImageFont.load_default(size=40)
bvp = ImageFont.truetype("fonts/BeVietnamPro-Regular.ttf", 40)
print(f"Pillow {PIL.__version__}")
print(f"Phông mặc định: {' '.join(mac_dinh.getname())}")

anh = Image.new("RGB", (1000, 230), "white")
d = ImageDraw.Draw(anh)
nhan = ImageFont.truetype("fonts/BeVietnamPro-Regular.ttf", 24)
d.text((30, 20), "Phông mặc định của Pillow:", font=nhan, fill="#5E6E69")
d.text((30, 52), CAU, font=mac_dinh, fill="#1B2A27")
d.text((30, 125), "Phông Be Vietnam Pro:", font=nhan, fill="#5E6E69")
d.text((30, 157), CAU, font=bvp, fill="#1B2A27")
anh.save("so_sanh_phong.png")

# Đếm ký tự có dấu mà phông mặc định không có hình (vẽ ra giống hệt
# ký tự "không tồn tại" U+FFFF)
def hinh(c):
    o = Image.new("L", (80, 80))
    ImageDraw.Draw(o).text((10, 10), c, font=mac_dinh, fill=255)
    return o.tobytes()


khong_co = hinh("￿")
thieu = sorted({c for c in CAU if ord(c) > 127 and hinh(c) == khong_co})
print(f"Ký tự phông mặc định thiếu: {' '.join(thieu) or 'không'}")
print("Ảnh so sánh: so_sanh_phong.png")
b64 = base64.b64encode(Path("so_sanh_phong.png").read_bytes()).decode()
Path("so_sanh_phong.html").write_text(
    "<!doctype html><meta charset='utf-8'><body style='margin:0;"
    "background:#E6EAEF;display:flex;align-items:center;justify-content:"
    f"center;height:100vh'><img src='data:image/png;base64,{b64}' "
    "style='width:1400px;border:2px solid #9AA'></body>", encoding="utf-8")
