"""Vẽ biểu đồ cột doanh thu theo tuần bằng Pillow, trả về dữ liệu PNG."""
import io

from PIL import Image, ImageDraw, ImageFont

CHU_THUONG = ["/System/Library/Fonts/Supplemental/Arial.ttf",
              "/Library/Fonts/Arial.ttf",
              "C:/Windows/Fonts/arial.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
CHU_DAM = ["/System/Library/Fonts/Supplemental/Arial Bold.ttf",
           "/Library/Fonts/Arial Bold.ttf",
           "C:/Windows/Fonts/arialbd.ttf",
           "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def phong(ds, co):
    """Chọn phông đầu tiên có trên máy (cần hỗ trợ tiếng Việt có dấu)."""
    for duong_dan in ds:
        try:
            return ImageFont.truetype(duong_dan, co)
        except OSError:
            continue
    return ImageFont.load_default(co)        # dự phòng, có thể thiếu dấu


def cot_theo_tuan(nhan, gia_tri, noi_bat, rong=1800, cao=780):
    """nhan: ['T41', ...]; gia_tri: triệu đồng; noi_bat: chỉ số cột tô đậm."""
    anh = Image.new("RGB", (rong, cao), "white")
    v = ImageDraw.Draw(anh)
    f_so, f_nhan = phong(CHU_DAM, 34), phong(CHU_THUONG, 32)
    le_trai, le_phai, tren, duoi = 40, 40, 70, 80
    vung_cao = cao - tren - duoi
    dinh = max(gia_tri) * 1.0
    n = len(gia_tri)
    o = (rong - le_trai - le_phai) / n
    for k in range(5):                               # lưới ngang nhạt
        y = tren + vung_cao * k / 4
        v.line([(le_trai, y), (rong - le_phai, y)], fill="#E6ECE9", width=2)
    day = tren + vung_cao
    for i, (nh, gt) in enumerate(zip(nhan, gia_tri)):
        x0 = le_trai + i * o + o * 0.16
        x1 = le_trai + (i + 1) * o - o * 0.16
        y0 = day - vung_cao * gt / dinh
        mau = "#1E6B52" if i == noi_bat else "#9CCDBA"
        v.rounded_rectangle([x0, y0, x1, day], radius=8, fill=mau)
        v.rectangle([x0, day - 8, x1, day], fill=mau)  # chân cột vuông
        so = f"{gt:.0f}"
        w = v.textlength(so, font=f_so)
        v.text(((x0 + x1) / 2 - w / 2, y0 - 46), so, font=f_so,
               fill="#18261F" if i == noi_bat else "#56665E")
        w = v.textlength(nh, font=f_nhan)
        v.text(((x0 + x1) / 2 - w / 2, day + 18), nh, font=f_nhan,
               fill="#18261F" if i == noi_bat else "#56665E")
    v.line([(le_trai, day), (rong - le_phai, day)], fill="#56665E", width=3)
    bo_nho = io.BytesIO()
    anh.save(bo_nho, "PNG")
    return bo_nho.getvalue()
