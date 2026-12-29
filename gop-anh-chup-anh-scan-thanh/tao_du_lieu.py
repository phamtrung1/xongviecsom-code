"""Tạo dữ liệu mẫu: 12 thư mục hồ sơ thanh toán gồm ảnh chụp điện thoại và ảnh scan.

Toàn bộ là dữ liệu tổng hợp (seed cố định 111): công ty, nhà cung cấp, số tiền đều
giả định. Cố ý cài sẵn các lỗi hay gặp ngoài đời để script gộp PDF phải xử lý.
"""
import io
import random
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

GOC = Path("ho_so_scan")
THU_MUC_FONT = Path(__file__).parent / "fonts"
A4 = (1240, 1754)            # trang A4 quét ở 150 dpi
DIEN_THOAI = (3024, 4032)    # ảnh 12 megapixel của điện thoại
MAT_BAN = (118, 92, 66)      # màu mặt bàn gỗ phía sau tờ giấy

# (thư mục, nhà cung cấp giả định, các file)
# file: (loại, tên file, tiêu đề, nhãn lớn, xoay EXIF)
#   loại: chup = ảnh chụp điện thoại, scan = ảnh scan xám, manhinh = ảnh chụp
#   màn hình có nền trong suốt, hong = ảnh chụp bị chép dở, rac = không phải ảnh
HO_SO = [
    ("HS-01_mua-van-phong-pham", "Văn phòng phẩm Minh Châu", [
        ("chup", "IMG_20261201_091204.jpg", "Hóa đơn GTGT", "HÓA ĐƠN", 0),
        ("chup", "IMG_20261201_091230.jpg", "Phiếu chi", "PHIẾU CHI", 0),
        ("chup", "IMG_20261201_091302.jpg", "Biên bản giao hàng", "GIAO HÀNG", 0),
    ]),
    ("HS-02_sua-may-lanh", "Điện lạnh Phú Gia", [
        ("chup", "IMG_20261202_140511.jpg", "Đề nghị thanh toán", "ĐỀ NGHỊ", 0),
        ("chup", "IMG_20261202_140547.jpg", "Biên bản nghiệm thu", "NGHIỆM THU", 0),
        ("manhinh", "hoa_don_dien_tu.png", "Hóa đơn điện tử", "HĐ ĐIỆN TỬ", 0),
    ]),
    ("HS-03_hop-dong-thue-xe", "Vận tải Sao Mai", [
        ("chup", "IMG_20261203_083012.jpg", "Đề nghị thanh toán", "ĐỀ NGHỊ", 6),
        ("chup", "IMG_20261203_083140.jpg", "Hóa đơn GTGT", "HÓA ĐƠN", 0),
    ] + [("scan", f"scan_{k}.png", "Hợp đồng thuê xe", f"Trang {k}/10", 0)
         for k in range(1, 11)]),
    ("HS-04_in-an-quang-cao", "In ấn Hồng Phát", [
        ("chup", "IMG_20261204_100215.jpg", "Báo giá", "BÁO GIÁ", 0),
        ("chup", "IMG_20261204_100248.jpg", "Hợp đồng in ấn", "HỢP ĐỒNG", 0),
        ("chup", "IMG_20261204_100320.jpg", "Hóa đơn GTGT", "HÓA ĐƠN", 8),
        ("chup", "IMG_20261204_100401.jpg", "Phiếu chi", "PHIẾU CHI", 0),
        ("rac", "Thumbs.db", "", "", 0),
    ]),
    ("HS-05_cong-tac-phi-da-nang", "Công tác Đà Nẵng", [
        ("chup", "IMG_20261205_070112.jpg", "Quyết định cử đi công tác", "QUYẾT ĐỊNH", 0),
        ("chup", "IMG_20261205_070140.jpg", "Vé máy bay", "VÉ MÁY BAY", 0),
        ("chup", "IMG_20261207_201533.jpg", "Hóa đơn khách sạn", "KHÁCH SẠN", 0),
        ("chup", "IMG_20261207_201610.jpg", "Hóa đơn taxi", "TAXI", 0),
        ("chup", "IMG_20261207_201644.jpg", "Hóa đơn ăn uống", "ĂN UỐNG", 0),
        ("chup", "IMG_20261208_090205.jpg", "Bảng kê công tác phí", "BẢNG KÊ", 0),
        ("rac", "IMG_20261207_201702.heic", "", "", 0),
    ]),
    ("HS-06_mua-may-tinh", "Tin học Tân Tiến", [
        ("scan", f"HD_mua_may_tinh_p{k}.jpg", "Hợp đồng mua bán", f"Trang {k}/12", 0)
        for k in range(1, 13)
    ]),
    ("HS-07_tiep-khach", "Nhà hàng Bến Sông", [
        ("chup", "IMG_20261208_121502.jpg", "Đề nghị thanh toán", "ĐỀ NGHỊ", 0),
        ("chup", "IMG_20261208_121530.jpg", "Hóa đơn GTGT", "HÓA ĐƠN", 0),
        ("hong", "IMG_20261208_121555.jpg", "Danh sách khách", "DS KHÁCH", 0),
        ("rac", "ghi_chu.txt", "", "", 0),
    ]),
    ("HS-08_bao-tri-thang-may", "Thang máy Đông Á", [
        ("scan", f"scan_{k}.png", "Hợp đồng bảo trì", f"Trang {k}/5", 0)
        for k in range(1, 6)
    ] + [("chup", "IMG_20261209_160020.jpg", "Biên bản nghiệm thu", "NGHIỆM THU", 6)]),
    ("HS-09_thue-kho", "Kho bãi Tân Cảng Xanh", [
        ("scan", f"scan_{k}.png", "Hợp đồng thuê kho", f"Trang {k}/8", 0)
        for k in range(1, 9)
    ]),
    ("HS-10_phi-chuyen-phat", "Chuyển phát Nhanh Việt", [
        ("chup", "IMG_20261210_173005.jpg", "Bảng kê vận đơn", "BẢNG KÊ", 0),
        ("chup", "IMG_20261210_173040.jpg", "Hóa đơn GTGT", "HÓA ĐƠN", 0),
        ("chup", "IMG_20261210_173112.jpg", "Phiếu chi", "PHIẾU CHI", 0),
        ("manhinh", "xac_nhan_chuyen_khoan.png", "Xác nhận chuyển khoản", "CHUYỂN KHOẢN", 0),
        ("rac", ".DS_Store", "", "", 0),
    ]),
    ("HS-11_dao-tao-nhan-vien", "Đào tạo Kỹ năng Mới", [
        ("chup", "IMG_20261211_080930.jpg", "Kế hoạch đào tạo", "KẾ HOẠCH", 0),
        ("chup", "IMG_20261211_081002.jpg", "Danh sách học viên", "HỌC VIÊN", 6),
        ("chup", "IMG_20261211_081045.jpg", "Hóa đơn GTGT", "HÓA ĐƠN", 0),
        ("chup", "IMG_20261211_081120.jpg", "Phiếu chi", "PHIẾU CHI", 0),
    ]),
    ("HS-12_hoan-ung-tam-ung", "", []),
]


def font(co, dam=False):
    ten = "BeVietnamPro-Bold.ttf" if dam else "BeVietnamPro-Regular.ttf"
    return ImageFont.truetype(str(THU_MUC_FONT / ten), co)


def chu_vua(d, chu, rong_toi_da, co, dam=True):
    """Giảm cỡ chữ cho tới khi dòng chữ vừa bề rộng cho phép."""
    while d.textlength(chu, font=font(co, dam)) > rong_toi_da:
        co -= 4
    return font(co, dam)


def ve_giay_to(d, w, tieu_de, nhan, ncc, so_tien, mau=20):
    """Vẽ nội dung một tờ chứng từ giả định lên khung rộng w."""
    giua = w // 2
    xam = (190, 190, 190) if isinstance(mau, tuple) else 190
    nhat = (90, 110, 150) if isinstance(mau, tuple) else 80
    d.text((80, 70), "CÔNG TY TNHH DỊCH VỤ HƯNG PHÁT (giả định)",
           font=font(30, True), fill=mau)
    d.text((80, 112), "Dữ liệu tổng hợp cho video, không phải chứng từ thật",
           font=font(24), fill=nhat)
    d.text((giua, 250), tieu_de.upper(), anchor="mm", fill=mau,
           font=chu_vua(d, tieu_de.upper(), w - 160, 52))
    d.text((giua, 320), f"Đơn vị: {ncc}", anchor="mm", fill=nhat,
           font=font(30))
    for y in range(420, 1240, 44):                 # các dòng chữ mờ
        d.rectangle((80, y, 80 + random.randint(480, w - 160), y + 14),
                    fill=xam)
    tien = f"Số tiền: {so_tien:,} đồng".replace(",", ".")
    d.text((80, 1280), tien, font=font(36, True), fill=mau)
    d.rectangle((80, 1420, w - 80, 1690), outline=mau, width=6)
    d.text((giua, 1555), nhan, anchor="mm", fill=mau,
           font=chu_vua(d, nhan, w - 220, 150))


def to_giay(tieu_de, nhan, ncc):
    im = Image.new("L", A4, 250)
    ve_giay_to(ImageDraw.Draw(im), A4[0], tieu_de, nhan, ncc,
               random.randint(12, 980) * 10_000)
    return im


def anh_chup(giay, nhieu):
    """Đặt tờ giấy lên mặt bàn, hơi nghiêng, thêm hạt nhiễu như ảnh điện thoại."""
    nen = Image.new("RGB", DIEN_THOAI, MAT_BAN)
    to = giay.convert("RGB").resize((2480, 3508))
    to = to.rotate(random.uniform(-2.5, 2.5), expand=True, fillcolor=MAT_BAN,
                   resample=Image.Resampling.BICUBIC)
    nen.paste(to, ((DIEN_THOAI[0] - to.width) // 2,
                   (DIEN_THOAI[1] - to.height) // 2))
    return Image.blend(nen, nhieu, 0.10)


def luu_anh_chup(anh, duong_dan, xoay_exif):
    """Lưu JPG. Nếu xoay_exif = 6 hoặc 8: lưu điểm ảnh nằm ngang và ghi chiều
    xoay vào thẻ EXIF Orientation (274), giống nhiều điện thoại khi chụp."""
    exif = Image.Exif()
    if xoay_exif == 6:
        anh = anh.rotate(90, expand=True)
    elif xoay_exif == 8:
        anh = anh.rotate(-90, expand=True)
    if xoay_exif:
        exif[274] = xoay_exif
    buf = io.BytesIO()
    anh.save(buf, "JPEG", quality=90, exif=exif)
    duong_dan.write_bytes(buf.getvalue())
    return buf.getvalue()


def anh_man_hinh(tieu_de, nhan, ncc):
    """Ảnh chụp màn hình PNG có nền trong suốt (RGBA)."""
    w, h = 1080, 1760
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, w - 20, h - 20), radius=48,
                        fill=(255, 255, 255, 255))
    ve_giay_to(d, w, tieu_de, nhan, ncc, random.randint(12, 980) * 10_000,
               mau=(20, 60, 120))
    return im


def main():
    random.seed(111)
    if GOC.exists():
        shutil.rmtree(GOC)
    nhieu = Image.effect_noise(DIEN_THOAI, 40).convert("RGB")
    nhieu_scan = Image.effect_noise(A4, 30)
    dem = {"chup": 0, "scan": 0, "manhinh": 0, "hong": 0, "rac": 0, "xoay": 0}
    for thu_muc, ncc, cac_file in HO_SO:
        noi = GOC / thu_muc
        noi.mkdir(parents=True)
        for loai, ten, tieu_de, nhan, xoay in cac_file:
            dem[loai] += 1
            dem["xoay"] += bool(xoay)
            p = noi / ten
            if loai == "chup":
                luu_anh_chup(anh_chup(to_giay(tieu_de, nhan, ncc), nhieu), p, xoay)
            elif loai == "hong":                  # file chép dở: chỉ còn 45%
                du = luu_anh_chup(anh_chup(to_giay(tieu_de, nhan, ncc), nhieu),
                                  p, xoay)
                p.write_bytes(du[: int(len(du) * 0.45)])
            elif loai == "scan":
                trang = Image.blend(to_giay(tieu_de, nhan, ncc), nhieu_scan, 0.06)
                trang.save(p, quality=90) if p.suffix == ".jpg" else trang.save(p)
            elif loai == "manhinh":
                anh_man_hinh(tieu_de, nhan, ncc).save(p)
            else:                                 # file rác, file HEIC giữ chỗ
                p.write_bytes(random.randbytes(2048))

    files = [p for p in GOC.rglob("*") if p.is_file()]
    tong = sum(p.stat().st_size for p in files)
    mb = f"{tong / 1_048_576:.1f}".replace(".", ",")
    so_anh = dem["chup"] + dem["scan"] + dem["manhinh"] + dem["hong"]
    print(f"Tạo dữ liệu mẫu (seed 111) trong thư mục {GOC}/")
    print(f"  {len(HO_SO)} thư mục hồ sơ, {len(files)} file, tổng {mb} MB")
    print(f"  {so_anh} file ảnh:")
    print(f"    {dem['chup'] + dem['hong']} ảnh chụp điện thoại "
          f"(JPG {DIEN_THOAI[0]}x{DIEN_THOAI[1]})")
    print(f"    {dem['scan']} ảnh scan xám (PNG/JPG {A4[0]}x{A4[1]})")
    print(f"    {dem['manhinh']} ảnh chụp màn hình nền trong suốt (PNG)")
    print("Lỗi cài sẵn:")
    print(f"  {dem['xoay']} ảnh lưu nằm ngang, chiều xoay ghi trong EXIF")
    print("  2 thư mục đánh số trang tới 10 và 12 (scan_10, p12...)")
    print(f"  {dem['hong']} ảnh bị chép dở (hỏng), 1 file HEIC của iPhone")
    print(f"  {dem['rac'] - 1} file không phải ảnh, 1 thư mục trống")


if __name__ == "__main__":
    main()
