"""Vẽ biểu đồ ra ảnh PNG bằng Pillow (không cần thư viện vẽ biểu đồ riêng)."""
from PIL import Image, ImageDraw, ImageFont

from cau_hinh import MAU_CANH_BAO, MAU_CHINH, NGUONG_DUNG_HAN

R, B = "fonts/BeVietnamPro-Regular.ttf", "fonts/BeVietnamPro-Bold.ttf"


def phong(file, co):
    return ImageFont.truetype(file, co)


def cot_ngang(nhan, gia_tri, duong_dan, tieu_de):
    """Biểu đồ cột ngang: mỗi tỉnh một thanh, ghi số ở cuối thanh."""
    rong, cao_dong = 1800, 64
    img = Image.new("RGB", (rong, 130 + cao_dong * len(nhan)), "white")
    v = ImageDraw.Draw(img)
    v.text((20, 20), tieu_de, fill=(30, 30, 30), font=phong(B, 40))
    lon_nhat = max(gia_tri)
    for i, (n, g) in enumerate(zip(nhan, gia_tri)):
        y = 110 + i * cao_dong
        v.text((20, y + 8), n, fill=(40, 40, 40), font=phong(R, 32))
        dai = int(1180 * g / lon_nhat)
        v.rectangle([400, y + 6, 400 + dai, y + cao_dong - 12], fill=MAU_CHINH)
        v.text((412 + dai, y + 8), f"{g:,}".replace(",", "."),
               fill=(40, 40, 40), font=phong(B, 32))
    img.save(duong_dan)


def cot_theo_ngay(theo_ngay, duong_dan, tieu_de):
    """Cột số đơn mỗi ngày; ngày có tỷ lệ đúng hạn dưới ngưỡng tô cam."""
    rong, cao, day, trai = 1800, 820, 700, 90
    img = Image.new("RGB", (rong, cao), "white")
    v = ImageDraw.Draw(img)
    v.text((20, 20), tieu_de, fill=(30, 30, 30), font=phong(B, 40))
    lon_nhat = theo_ngay["don"].max()
    buoc = (rong - trai - 30) / len(theo_ngay)
    for moc in range(0, lon_nhat + 1, 40):        # vạch chia trục dọc
        y = day - (day - 120) * moc / lon_nhat
        v.line([trai, y, rong - 30, y], fill=(225, 225, 225), width=2)
        v.text((20, y - 18), str(moc), fill=(90, 90, 90), font=phong(R, 26))
    for i, (ngay, d) in enumerate(theo_ngay.iterrows()):
        x = trai + i * buoc
        y = day - (day - 120) * d["don"] / lon_nhat
        mau = MAU_CANH_BAO if d["dung_han"] < NGUONG_DUNG_HAN else MAU_CHINH
        v.rectangle([x + 6, y, x + buoc - 6, day], fill=mau)
        v.text((x + buoc / 2, day + 22), str(ngay), anchor="mm",
               fill=(60, 60, 60), font=phong(R, 24))
    v.rectangle([trai, 770, trai + 30, 795], fill=MAU_CHINH)
    v.text((trai + 42, 768), f"Đúng hạn từ {NGUONG_DUNG_HAN}%",
           fill=(60, 60, 60), font=phong(R, 26))
    v.rectangle([trai + 330, 770, trai + 360, 795], fill=MAU_CANH_BAO)
    v.text((trai + 372, 768), f"Đúng hạn dưới {NGUONG_DUNG_HAN}%",
           fill=(60, 60, 60), font=phong(R, 26))
    img.save(duong_dan)
