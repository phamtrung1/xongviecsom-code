"""Tạo thiệp chúc mừng sinh nhật hàng loạt cho một tháng: mỗi người một file
PNG (gửi qua tin nhắn, email) và một file PDF gộp để in.

Cách chạy:  python tao_thiep.py [tháng]      (mặc định tháng 1)
"""
import random
import sys
import unicodedata
from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont

from cau_hinh import CONG_TY, LOI_CHUC, NAM

THANG = int(sys.argv[1]) if len(sys.argv) > 1 else 1
W, H = 1200, 800
MAU = {"Kinh doanh": "#C8553D", "Kho vận": "#2E6B8F", "Kế toán": "#4F7942",
       "Hành chính – Nhân sự": "#8E5BA8", "Kỹ thuật": "#D08C1F",
       "Chăm sóc KH": "#1F8A8A"}


def phong_chu(co, dam=False):
    ten = "BeVietnamPro-Bold.ttf" if dam else "BeVietnamPro-Regular.ttf"
    return ImageFont.truetype(f"fonts/{ten}", co)


def vua_khung(ve, chu, co_lon, co_nho, rong):
    """Giảm cỡ chữ cho tới khi dòng chữ lọt khung rộng tối đa."""
    for co in range(co_lon, co_nho - 1, -2):
        if ve.textlength(chu, font=phong_chu(co, True)) <= rong:
            return co
    return co_nho


def xuong_dong(ve, chu, font, rong):
    dong, hien = [], ""
    for tu in chu.split():
        thu = f"{hien} {tu}".strip()
        if ve.textlength(thu, font=font) <= rong:
            hien = thu
        else:
            dong.append(hien)
            hien = tu
    return dong + [hien]


def khong_dau(s):
    s = unicodedata.normalize("NFD", s.replace("Đ", "D").replace("đ", "d"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def ve_thiep(r, stt):
    mau = MAU.get(r["Phòng ban"], "#2E6B8F")
    anh = Image.new("RGB", (W, H), "#FFF8EE")
    ve = ImageDraw.Draw(anh)
    ngau_nhien = random.Random(r["Mã NV"])       # hoa giấy cố định theo người
    for _ in range(60):
        x, y, k = ngau_nhien.randint(0, W), ngau_nhien.randint(0, H), 9
        if (50 < y < 760 and 70 < x < 1130) or (y > 740 and x > 880):
            continue
        ve.ellipse([x - k, y - k, x + k, y + k], fill=ngau_nhien.choice(
            [mau, "#F2C14E", "#E58FA0", "#7FB7BE"]))
    ve.rectangle([0, 0, W, 16], fill=mau)
    ve.rectangle([0, H - 16, W, H], fill=mau)
    giua = lambda y, chu, f, m: ve.text((W / 2, y), chu, font=f, fill=m,
                                        anchor="mm")
    giua(80, CONG_TY, phong_chu(28), "#55606B")
    giua(185, "CHÚC MỪNG SINH NHẬT", phong_chu(66, True), mau)
    co = vua_khung(ve, r["Họ tên"], 88, 52, 1040)
    giua(305, r["Họ tên"], phong_chu(co, True), "#1E2A33")
    giua(385, r["Phòng ban"], phong_chu(34), "#55606B")
    ten_goi = r["Họ tên"].split()[-1]
    loi = LOI_CHUC[stt % len(LOI_CHUC)].format(ten=ten_goi)
    f = phong_chu(34)
    for i, d in enumerate(xuong_dong(ve, loi, f, 960)):
        giua(470 + i * 50, d, f, "#1E2A33")
    giua(650, f"Sinh nhật: {r['Thứ']}, {r['Sinh nhật']}/{NAM}",
         phong_chu(30, True), mau)
    giua(705, "Ban Giám đốc và Công đoàn công ty", phong_chu(26), "#55606B")
    ve.text((W - 24, H - 30), "Mẫu minh họa · tên giả định",
            font=phong_chu(18), fill="#9AA3AB", anchor="rs")
    return anh, co


ds = pd.read_excel(f"sinh_nhat_{NAM}.xlsx", sheet_name=f"T{THANG:02d}",
                   dtype=str)
thu_muc = Path(f"thiep/T{THANG:02d}")
thu_muc.mkdir(parents=True, exist_ok=True)
print(f"Tháng {THANG:02d}/{NAM}: {len(ds)} người có sinh nhật → "
      f"{len(ds)} thiệp")
print("  Sinh nhật      → Ngày chúc   Họ tên")
anh_pdf, thu_nho = [], []
for stt, r in ds.reset_index(drop=True).iterrows():
    anh, co = ve_thiep(r, stt)
    ten_file = f"{r['Mã NV']}_{khong_dau(r['Họ tên'].split()[-1])}.png"
    anh.save(thu_muc / ten_file)
    anh_pdf.append(anh)
    if co < 88:
        thu_nho.append(f"{r['Họ tên']} (cỡ 88 → {co})")
    print(f"  {r['Sinh nhật']} {r['Thứ']:<9}→ {r['Ngày chúc']}  "
          f"{r['Họ tên']:<31}{ten_file}")
pdf = Path(f"thiep/thiep_T{THANG:02d}_{NAM}.pdf")
anh_pdf[0].save(pdf, save_all=True, append_images=anh_pdf[1:],
                resolution=150)
for t in thu_nho:
    print(f"Tên dài, đã thu nhỏ chữ: {t}")
print(f"Đã ghi {len(anh_pdf)} file PNG vào {thu_muc}/ và {pdf}")
kb = f"{pdf.stat().st_size / 1024:,.0f}".replace(",", ".")
print(f"  (PDF {len(anh_pdf)} trang, {kb} KB, mỗi trang một thiệp)")
