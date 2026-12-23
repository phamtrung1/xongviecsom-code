"""Tạo dữ liệu GIẢ LẬP: danh sách nhân viên (Excel) và thư mục ảnh thẻ.

Ảnh là hình minh họa vẽ bằng Pillow, không phải ảnh người thật.
Seed cố định nên chạy lại luôn ra đúng dữ liệu này.
"""
import random
import unicodedata
from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font
from PIL import Image, ImageDraw

import cau_hinh as ch

rng = random.Random(84)
HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ",
      "Đặng", "Bùi", "Đỗ", "Hồ", "Ngô", "Dương", "Lý"]
DEM = {"nam": ["Văn", "Hữu", "Đức", "Minh", "Quốc", "Thanh", "Gia"],
       "nữ": ["Thị", "Ngọc", "Thu", "Mỹ", "Thanh", "Kim", "Bảo"]}
TEN = {"nam": ["An", "Bình", "Cường", "Dũng", "Hải", "Hiếu", "Khoa", "Long",
               "Nam", "Phúc", "Quân", "Sơn", "Tài", "Thắng", "Vinh"],
       "nữ": ["Anh", "Chi", "Dung", "Giang", "Hà", "Hạnh", "Hương", "Lan",
              "Linh", "Mai", "Nhung", "Oanh", "Phương", "Thảo", "Trang"]}
CHUC_DANH = {
    "Hành chính – Nhân sự": ["Chuyên viên nhân sự", "Nhân viên hành chính"],
    "Kế toán": ["Kế toán viên", "Kế toán công nợ"],
    "Kinh doanh": ["Nhân viên kinh doanh", "Trưởng nhóm kinh doanh"],
    "Kho vận": ["Thủ kho", "Nhân viên giao nhận"],
    "Sản xuất": ["Công nhân đóng gói", "Tổ trưởng sản xuất",
                 "Nhân viên kiểm hàng"],
}


def nguoi_moi():
    gioi = rng.choice(["nam", "nữ"])
    ten = f"{rng.choice(HO)} {rng.choice(DEM[gioi])} {rng.choice(TEN[gioi])}"
    bp = rng.choice(list(CHUC_DANH))
    vao = date(2018, 1, 1) + timedelta(days=rng.randrange(3000))
    return ten, bp, rng.choice(CHUC_DANH[bp]), vao


def ve_chan_dung(w, h):
    """Hình người minh họa trên phông xanh, kiểu ảnh thẻ."""
    anh = Image.new("RGB", (w, h), "#CFE3F5")
    d = ImageDraw.Draw(anh)
    s, cx = min(w, h * 0.75), w / 2
    ao = rng.choice(["#2F3E56", "#5B6770", "#FFFFFF", "#3C5A40", "#7A2E2E"])
    da = rng.choice(["#F1C9A5", "#E0AC83", "#C68C63"])
    d.ellipse([cx - .62 * s, h * .74, cx + .62 * s, h * 1.3], fill=ao)
    d.rectangle([cx - .09 * s, h * .55, cx + .09 * s, h * .78], fill=da)
    d.ellipse([cx - .25 * s, h * .2, cx + .25 * s, h * .62], fill=da)
    d.chord([cx - .27 * s, h * .16, cx + .27 * s, h * .5], 180, 360,
            fill="#2B2420")
    return anh


# 1) Danh sách 25 nhân viên + 1 dòng gõ trùng mã
dong = [[f"NV{i:04d}", *nguoi_moi()] for i in range(1, 26)]
dong.append(["NV0018", *nguoi_moi()])                 # gõ nhầm mã: trùng
sua = {  # lỗi hay gặp khi dán từ nhiều nguồn
    "NV0004": ("ten", "  trần   thị  mỹ   duyên "),     # thừa khoảng trắng
    "NV0011": ("ten", "LÊ VĂN HẬU"),                    # gõ toàn chữ hoa
    "NV0016": ("ten", unicodedata.normalize("NFD", "ngô hoàng yến")),
    "NV0007": ("ten", "Nguyễn Huỳnh Thị Bảo Ngọc"),      # tên dài
    "NV0020": ("ten", "Tôn Nữ Thị Diễm Phương"),
    "NV0012": ("ma", "nv0012 "),                        # chữ thường, dấu cách
    "NV0015": ("ma", "NV 0015"),
    "NV0023": ("ma", "NV-0023"),
}
for d in dong[:25]:
    if d[0] in sua:
        cot, gia_tri = sua[d[0]]
        d[0 if cot == "ma" else 1] = gia_tri

wb = Workbook()
ws = wb.active
ws.title = "Nhân viên"
ws.append(["STT", "Mã NV", "Họ tên", "Bộ phận", "Chức danh", "Ngày vào làm"])
for i, (ma, ten, bp, cd, vao) in enumerate(dong, 1):
    ws.append([i, ma, ten, bp, cd, vao])
    ws.cell(i + 1, 6).number_format = "dd/mm/yyyy"
for c in ws[1]:
    c.font = Font(bold=True)
wb.save(ch.FILE_DANH_SACH)
ws["B1"] = "Mã nhân viên"                     # bản có tên cột khác, để thử lỗi
wb.save("danh_sach_sai_cot.xlsx")

# 2) Ảnh thẻ: đặt tên theo mã NV, cố ý lẫn đuôi file và kích thước
thu_muc = Path(ch.THU_MUC_ANH)
thu_muc.mkdir(exist_ok=True)
dac_biet = {"NV0003": ("NV0003.jpg", 450, 600),
            "NV0007": ("nv0007.JPG", 450, 600),    # tên file chữ thường
            "NV0010": ("NV0010.jpeg", 800, 600),   # ảnh chụp ngang
            "NV0006": ("NV0006.png", 120, 160)}    # ảnh quá nhỏ
thieu_anh = {"NV0009", "NV0021"}
so_anh = 0
for i in range(1, 26):
    ma = f"NV{i:04d}"
    if ma in thieu_anh:
        continue
    ten_file, w, h = dac_biet.get(ma, (f"{ma}.png", 450, 600))
    ve_chan_dung(w, h).save(thu_muc / ten_file)
    so_anh += 1
ve_chan_dung(450, 600).save(thu_muc / "NV0099.png")   # ảnh thừa
so_anh += 1

print(f"Đã tạo {ch.FILE_DANH_SACH}: {len(dong)} dòng, "
      f"{len(CHUC_DANH)} bộ phận (seed 84)")
print(f"Đã tạo {ch.THU_MUC_ANH}/: {so_anh} ảnh minh họa (không phải ảnh thật)")
print("Lỗi cài sẵn trong dữ liệu:")
print("  3 mã NV viết lệch: 'nv0012 ', 'NV 0015', 'NV-0023'")
print("  3 họ tên lệch: thừa dấu cách, toàn chữ hoa, Unicode tổ hợp")
print("  1 mã NV bị gõ trùng: NV0018 xuất hiện 2 lần")
print("  2 người chưa có ảnh: NV0009, NV0021")
print("  1 ảnh thừa không có trong danh sách: NV0099.png")
print("  Ảnh lệch: 1 ảnh chụp ngang, 1 ảnh 120x160 px, đuôi .jpg/.JPG/.jpeg")
