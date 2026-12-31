"""Tạo dữ liệu GIẢ LẬP: danh sách khách hàng (Excel) và một thư mục hồ sơ
quý 4 để lẫn lộn của 12 khách hàng. Seed cố định, chạy lại ra đúng như cũ."""
import io
import random
import shutil
from datetime import datetime
from pathlib import Path

from fpdf import FPDF
from openpyxl import Workbook
from PIL import Image, ImageDraw

from cau_hinh import DANH_SACH, THU_MUC_GOC

rng = random.Random(48)
GOC = Path(THU_MUC_GOC)
shutil.rmtree(GOC, ignore_errors=True)
(GOC / "anh_dien_thoai").mkdir(parents=True)

KHACH = [
    ("KH001", "Công ty TNHH Thương mại Thành Đạt", "thanhdat"),
    ("KH002", "Công ty CP Nội thất Phú Gia", "phugia"),
    ("KH003", "Hộ kinh doanh Bánh mì Hương Quê", "huongque"),
    ("kh004 ", "Công ty TNHH Vận tải Đông Hải", "donghai"),
    ("KH005", "Công ty TNHH In ấn Sao Mai", "saomai"),
    ("KH006", "Công ty CP Xây dựng An Phát", "anphat"),
    ("KH007", "Công ty TNHH Dược phẩm Minh Tâm", "minhtam"),
    ("KH008", "Cửa hàng Vật liệu Hòa Bình", "hoabinh"),
    ("KH009", "Công ty TNHH Du lịch Biển Xanh", "bienxanh"),
    ("KH010", "Công ty TNHH Thực phẩm Lộc Phát", "locphat"),
    ("KH011", "Công ty CP Cơ khí Tân Tiến", "tantien"),
    ("KH012", "Công ty TNHH Giáo dục Ánh Dương", "anhduong"),
]
wb = Workbook()
ws = wb.active
ws.title = "Khách hàng"
ws.append(["Mã KH", "Tên khách hàng", "Email nhận"])
for ma, ten, mien in KHACH:
    ws.append([ma, ten, f"ketoan@{mien}.example"])
wb.save(DANH_SACH)


def anh_scan(rong, cao, nhieu):
    """Ảnh giống bản scan/ảnh chụp: nền sáng, các dòng chữ giả, có hạt nhiễu."""
    nen = Image.frombytes("L", (rong, cao), rng.randbytes(rong * cao))
    trang = Image.new("L", (rong, cao), 245)
    ve = ImageDraw.Draw(trang)
    for y in range(cao // 12, cao - cao // 12, max(14, cao // 40)):
        x2 = rng.randint(rong // 2, rong - rong // 10)
        ve.rectangle([rong // 12, y, x2, y + max(4, cao // 160)], fill=60)
    return Image.blend(trang, nen, nhieu)


def ghi_jpg(duong_dan, rong, cao, nhieu, chat_luong=85):
    anh_scan(rong, cao, nhieu).save(duong_dan, "JPEG", quality=chat_luong)


def ghi_pdf(duong_dan, tieu_de, rong=900, cao=1270, nhieu=0.10):
    """PDF một trang chứa ảnh scan, giống hóa đơn, tờ khai được scan lại."""
    buf = io.BytesIO()
    anh_scan(rong, cao, nhieu).save(buf, "JPEG", quality=80)
    pdf = FPDF()
    pdf.set_creation_date(datetime(2027, 1, 5, 9, 0, 0))
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, tieu_de)
    pdf.image(buf, x=10, y=20, w=190)
    pdf.output(str(duong_dan))


def ghi_csv(duong_dan, so_dong):
    dong = ["Ngay,So hoa don,Ma hang,So luong,Don gia,Thanh tien"]
    for i in range(so_dong):
        sl, dg = rng.randint(1, 40), rng.randrange(5_000, 900_000, 500)
        dong.append(f"{rng.randint(1, 28):02d}/{rng.randint(10, 12)}/2026,"
                    f"{rng.randint(1, 9999):07d},SP{rng.randint(1, 300):04d},"
                    f"{sl},{dg},{sl * dg}")
    Path(duong_dan).write_text("\n".join(dong) + "\n", encoding="utf-8")


# Mỗi khách hàng một kiểu đặt tên tệp, giống ngoài đời mỗi người một thói quen
KIEU = ["{ma}_{ten}", "{ma} - {ten}", "{thuong}_{ten}", "KH-{so} {ten}"]
dem = {"pdf": 0, "csv": 0, "jpg": 0}
for i, (ma, ten, _) in enumerate(KHACH):
    ma = ma.strip().upper()
    if ma == "KH009":                      # khách hàng chưa gửi hồ sơ nào
        continue
    kieu = KIEU[i % len(KIEU)]

    def ten_tep(phan):
        return kieu.format(ma=ma, thuong=ma.lower(), so=ma[2:], ten=phan)

    for _ in range(rng.randint(2, 6)):
        t = rng.randint(10, 12)
        ghi_pdf(GOC / ten_tep(f"hoa-don_T{t}-2026_{rng.randint(1, 999):03d}.pdf"),
                f"HOA DON {ma}")
        dem["pdf"] += 1
    for loai in rng.sample(["GTGT", "TNCN", "TNDN"], rng.randint(1, 2)):
        ghi_pdf(GOC / ten_tep(f"to-khai-{loai}-Q4.pdf"), f"TO KHAI {loai}")
        dem["pdf"] += 1
    for t in rng.sample([10, 11, 12], rng.randint(1, 3)):
        ghi_csv(GOC / ten_tep(f"bang-ke-ban-ra_T{t}.csv"),
                rng.randint(800, 3000))
        dem["csv"] += 1
    for k in range(rng.randint(0, 3)):
        ghi_jpg(GOC / "anh_dien_thoai" / ten_tep(f"phieu-chi-{k + 1:02d}.jpg"),
                1000, 1400, 0.12)
        dem["jpg"] += 1
    if rng.random() < 0.4:
        ghi_pdf(GOC / ten_tep("hop-dong-dich-vu-2027.pdf"), "HOP DONG")
        dem["pdf"] += 1
    if ma == "KH006":                      # ảnh công trình chụp điện thoại, rất nặng
        for k in range(14):
            ghi_jpg(GOC / "anh_dien_thoai" / ten_tep(f"anh-cong-trinh-{k + 1:02d}.jpg"),
                    2000, 1500, 0.55, 92)
            dem["jpg"] += 1

# Bẫy hay gặp: bản sao trùng nội dung, mã không có trong danh sách,
# tệp không có mã, tệp tạm của Office và tệp hệ thống
tat_ca = sorted(p for p in GOC.rglob("*.pdf"))
for p in rng.sample(tat_ca, 4):
    shutil.copy(p, p.with_name(p.stem + " - Copy" + p.suffix))
ghi_pdf(GOC / "KH013_hoa-don_T12-2026_017.pdf", "HOA DON KH013")
ghi_pdf(GOC / "bao-gia-dich-vu-ke-toan-2027.pdf", "BAO GIA")
(GOC / "~$KH002_so-cai.xlsx").write_bytes(b"\x00" * 165)
(GOC / ".DS_Store").write_bytes(b"\x00" * 6148)
(GOC / "anh_dien_thoai" / "Thumbs.db").write_bytes(b"\x00" * 4096)

tep = [p for p in GOC.rglob("*") if p.is_file()]
mb = sum(p.stat().st_size for p in tep) / 1024 ** 2
print(f"Đã tạo {DANH_SACH}: {len(KHACH)} khách hàng (dữ liệu giả lập)")
print(f"Đã tạo thư mục {THU_MUC_GOC}/: {len(tep)} tệp, "
      f"{mb:.1f} MB".replace(".", ","))
print(f"  PDF: {dem['pdf']} · CSV: {dem['csv']} · ảnh JPG: {dem['jpg']}")
print("  Bẫy cài sẵn: 4 bản sao '- Copy', 1 tệp mã KH013 không có trong")
print("  danh sách, 1 tệp không có mã, 3 tệp tạm/tệp hệ thống,")
print("  KH009 không có tệp nào, mã 'kh004 ' trong Excel viết thường, thừa cách")
