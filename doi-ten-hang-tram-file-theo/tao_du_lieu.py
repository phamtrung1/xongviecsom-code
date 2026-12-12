"""Tạo dữ liệu GIẢ LẬP: thư mục hồ sơ nhân sự vừa scan + danh sách Excel.

Công ty giả định, tên người là tên giả, seed cố định 2026: chạy lại lúc nào
cũng ra đúng các con số. Cố tình cài sẵn những lỗi hay gặp ngoài đời.
"""
import csv
import platform
import random
import shutil
from pathlib import Path

import fpdf
import openpyxl
import PIL
from fpdf import FPDF
from PIL import Image, ImageDraw

from ten_file import tao_ten_moi

print(f"Python {platform.python_version()} · openpyxl {openpyxl.__version__}"
      f" · fpdf2 {fpdf.__version__} · Pillow {PIL.__version__}")

rd = random.Random(2026)
HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Đặng", "Bùi", "Đỗ",
      "Ngô", "Dương", "Lý", "Hồ", "Phan", "Mai", "Tạ", "Trịnh", "Lương"]
DEM = ["Văn", "Thị", "Minh", "Thu", "Quốc", "Ngọc", "Đức", "Thanh", "Mỹ"]
TEN = ["An", "Bình", "Châu", "Dũng", "Giang", "Hà", "Hiếu", "Khoa", "Lệ",
       "Linh", "Lộc", "Nga", "Phát", "Quân", "Sương", "Tâm", "Thảo", "Uyên",
       "Vinh", "Yến", "Đạt", "Ánh"]
# Loại giấy tờ: nhân sự mỗi người gõ một kiểu
CACH_GO = {
    "HDLD": ["Hợp đồng lao động", "hợp đồng lao động", "Hợp đồng", "HĐLĐ"],
    "CCCD": ["Căn cước công dân", "Căn cước", "CCCD", "căn cước"],
    "SYLL": ["Sơ yếu lý lịch", "sơ yếu lý lịch", "Lý lịch"],
    "BANG": ["Bằng tốt nghiệp", "Văn bằng"],
    "GKSK": ["Giấy khám sức khỏe", "Khám sức khoẻ"],
    "ANH": ["Ảnh thẻ", "ảnh thẻ"],
}
LOAI = list(CACH_GO)

# 1) Hồ sơ giấy của nhân viên, mỗi người 2-3 loại giấy tờ, đủ 296 bộ
nhan_vien, ho_so = [], []                    # ho_so: (mã NV, họ tên, loại)
while len(ho_so) < 296:
    ma = f"NV{101 + len(nhan_vien):04d}"
    ten = f"{rd.choice(HO)} {rd.choice(DEM)} {rd.choice(TEN)}"
    nhan_vien.append((ma, ten))
    for loai in sorted(rd.sample(LOAI, rd.choice([2, 2, 3])), key=LOAI.index):
        ho_so.append((ma, ten, loai))
ho_so = ho_so[:296]
pdf_thuong = [k for k, h in enumerate(ho_so) if h[2] not in ("ANH", "HDLD")]
co_hd = [k for k, h in enumerate(ho_so) if h[2] == "HDLD"]
# 2 người có thêm hợp đồng gia hạn -> sẽ trùng tên mới
gia_han = rd.sample(co_hd, 2)
for k in gia_han:
    ho_so.append(ho_so[k])
# 3 hồ sơ đồng nghiệp đã đổi tên tay tuần trước; 2 hồ sơ trong đó bị scan lại
da_doi_tay = rd.sample(pdf_thuong, 3)
for k in da_doi_tay[:2]:
    ho_so.append(ho_so[k])

# 2) Tạo file: ảnh thẻ chụp bằng điện thoại (.JPG), còn lại là PDF scan
goc = Path("ho_so_scan")
shutil.rmtree(goc, ignore_errors=True)
goc.mkdir()
ten_goc, so_anh = [], 0
for k, (ma, ten, loai) in enumerate(ho_so):
    noi_dung = f"Ho so gia lap so {k + 1} - {ma} - {loai}"
    if loai == "ANH":
        so_anh += 1
        ten_file = f"IMG_{4500 + so_anh}.JPG"
        anh = Image.new("RGB", (240, 320), (225, 232, 240))
        ImageDraw.Draw(anh).text((12, 150), noi_dung[:30], fill=(30, 30, 30))
        anh.save(goc / ten_file, quality=70)
    else:
        ten_file = f"Scan_{k + 1 - so_anh:04d}.pdf"
        pdf = FPDF(format=(148, 210))                    # khổ A5, đơn vị mm
        pdf.add_page()
        pdf.set_font("Helvetica", size=14)
        pdf.cell(text=noi_dung)
        pdf.output(str(goc / ten_file))
    ten_goc.append(ten_file)

# 3) Danh sách Excel do phòng nhân sự lập
dong = []
for k, (ma, ten, loai) in enumerate(ho_so):
    dong.append([ten_goc[k], ma, ten, rd.choice(CACH_GO[loai])])
binh_thuong = [k for k in pdf_thuong if k not in da_doi_tay]
chon = rd.sample(binh_thuong, 4 + 3 + 2 + 1 + 5)
ngoai_ds, go_sai = chon[:4], chon[4:7]
thieu_ma, loai_la, thua_cach = chon[7:9], chon[9], chon[10:]
dong[go_sai[0]][0] = dong[go_sai[0]][0].replace("0", "O", 1)   # chữ O
dong[go_sai[1]][0] = dong[go_sai[1]][0].replace("_", " ")      # dấu cách
dong[go_sai[2]][0] = dong[go_sai[2]][0].rsplit(".", 1)[0]      # thiếu đuôi
for k in thieu_ma:
    dong[k][1] = None
dong[loai_la][3] = "Giấy xác nhận cư trú"
for k in thua_cach:
    dong[k][0] = f" {dong[k][0]}  "
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Danh sách"
ws.append(["STT", "Tên file gốc", "Mã NV", "Họ tên", "Loại giấy tờ"])
stt = 0
for k, d in enumerate(dong):
    if k not in ngoai_ds:
        stt += 1
        ws.append([stt] + d)
wb.save("danh_sach_doi_ten.xlsx")
with open("bang_danh_sach.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows(ws.iter_rows(max_row=7, values_only=True))

# 4) Đồng nghiệp đã đổi tay 3 file tuần trước (theo đúng mẫu tên mới)
for k in da_doi_tay:
    moi, _ = tao_ten_moi(dong[k][1], dong[k][2], dong[k][3], ".pdf")
    (goc / ten_goc[k]).rename(goc / moi)

# 5) Thư mục scan của tháng trước: máy scan đánh số lại từ 0001
cu = Path("ho_so_scan_T10")
shutil.rmtree(cu, ignore_errors=True)
cu.mkdir()
for i in range(1, 121):
    (cu / f"Scan_{i:04d}.pdf").write_bytes(b"%PDF-1.3 ho so thang 10 " +
                                          str(i).encode())

so_file = len(list(goc.iterdir()))
print("Đã tạo ho_so_scan/ và danh_sach_doi_ten.xlsx (dữ liệu giả lập, seed 2026)")
print(f"Thư mục ho_so_scan: {so_file} file ({so_file - so_anh} PDF scan,"
      f" {so_anh} ảnh .JPG)")
print(f"Danh sách Excel   : {stt} dòng, {len({h[0] for h in ho_so})}"
      " nhân viên")
print("Các vấn đề cài sẵn để kiểm tra script:")
print(f"  File có trong thư mục nhưng thiếu trong danh sách: {len(ngoai_ds)}")
print(f"  Gõ sai tên file gốc (O thay 0, cách, thiếu đuôi) : {len(go_sai)}")
print(f"  Tên file gốc có khoảng trắng thừa               : {len(thua_cach)}")
print(f"  Ô Mã NV bỏ trống                                : {len(thieu_ma)}")
print("  Loại giấy tờ chưa có trong bảng tra             : 1")
print("  Người có 2 hợp đồng (gia hạn)                   : 2")
print(f"  File đã được đổi tên tay từ tuần trước          : {len(da_doi_tay)}")
print("  Hồ sơ bị scan lại lần hai                       : 2")
print("Thư mục tháng trước ho_so_scan_T10: 120 file Scan_0001 đến Scan_0120")
print("6 dòng đầu danh sách:")
for d in ws.iter_rows(min_row=2, max_row=7, values_only=True):
    print(f"  {d[0]:>2} {d[1]:<14} {d[2]} {d[3]:<20} {d[4]}")
