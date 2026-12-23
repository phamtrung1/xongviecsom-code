"""Vẽ một thẻ nhân viên (ảnh PNG 300 dpi) bằng Pillow."""
from PIL import Image, ImageDraw, ImageFont, ImageOps

import cau_hinh as ch
from ma_qr import anh_qr, tao_qr

RONG = round(ch.RONG_MM / 25.4 * ch.DPI)          # 638 px
CAO = round(ch.CAO_MM / 25.4 * ch.DPI)            # 1011 px
O_ANH = (169, 180)                                # góc trên trái khung ảnh
O_QR = (30, 760)                                  # góc trên trái mã QR
CO_TEN, CO_TEN_NHO_NHAT = 44, 28


def phong(dam: bool, co: int):
    ten = "Bold" if dam else "Regular"
    return ImageFont.truetype(f"fonts/BeVietnamPro-{ten}.ttf", co)


def co_chu_vua(d, chu, rong_toi_da):
    """Giảm cỡ chữ cho tới khi vừa chiều ngang (không nhỏ hơn mức tối thiểu)."""
    co = CO_TEN
    while co > CO_TEN_NHO_NHAT and d.textlength(chu, font=phong(True, co)) \
            > rong_toi_da:
        co -= 2
    return co, d.textlength(chu, font=phong(True, co)) <= rong_toi_da


def ve_the(nv: dict, anh_goc: Image.Image):
    """Trả về (ảnh thẻ, cỡ chữ họ tên, họ tên có vừa không)."""
    mau = ch.MAU_BO_PHAN.get(nv["bo_phan"], "#333333")
    the = Image.new("RGB", (RONG, CAO), "white")
    d = ImageDraw.Draw(the)
    d.rectangle([0, 0, RONG, 150], fill=mau)
    d.text((RONG / 2, 50), ch.CONG_TY, font=phong(True, 25), fill="white",
           anchor="mm")
    d.text((RONG / 2, 102), "THẺ NHÂN VIÊN", font=phong(True, 40),
           fill="white", anchor="mm")
    # Ảnh: cắt giữa cho đúng tỷ lệ 3 x 4, không kéo méo
    anh = ImageOps.fit(anh_goc.convert("RGB"), ch.ANH_TOI_THIEU,
                       Image.Resampling.LANCZOS, centering=(0.5, 0.4))
    the.paste(anh, O_ANH)
    x, y = O_ANH
    d.rectangle([x - 4, y - 4, x + 303, y + 403], outline=mau, width=4)
    # Họ tên in hoa, tự thu nhỏ nếu dài
    ten = nv["ho_ten"].upper()
    co, vua = co_chu_vua(d, ten, RONG - 60)
    d.text((RONG / 2, 630), ten, font=phong(True, co), fill="#111111",
           anchor="mm")
    d.text((RONG / 2, 683), nv["chuc_danh"], font=phong(False, 30),
           fill="#222222", anchor="mm")
    d.text((RONG / 2, 724), nv["bo_phan"], font=phong(False, 26), fill=mau,
           anchor="mm")
    # Mã QR chỉ chứa tiền tố công ty + mã NV
    ma_tran, _ = tao_qr(ch.TIEN_TO_QR + nv["ma"])
    the.paste(anh_qr(ma_tran, o_px=8), O_QR)
    d.text((300, 805), "Mã nhân viên", font=phong(False, 24), fill="#555555")
    d.text((300, 840), nv["ma"], font=phong(True, 54), fill="#111111")
    d.text((300, 930), ch.HIEU_LUC, font=phong(False, 21), fill="#555555")
    return the, co, vua
