"""Tạo kho tài liệu GIẢ LẬP: hợp đồng Word, công văn PDF, bảng kê Excel.

Mọi tên công ty là tên giả định. Seed cố định nên chạy lại ra đúng như cũ.
Đáp án (file nào nhắc "Phúc Thịnh", viết kiểu gì) được ghi vào dap_an.json
để lát nữa đối chiếu với kết quả tìm kiếm.
"""
import json
import random
import shutil
import unicodedata
import zipfile
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape

from fpdf import FPDF
from openpyxl import Workbook
from PIL import Image, ImageDraw, ImageFont

rng = random.Random(112)
GOC = Path("kho_tai_lieu")
NAM = [2024, 2025, 2026]
CTY = "Công ty CP Thiết bị Lam Viên"
DICH = "Công ty TNHH Vật tư Phúc Thịnh"         # đối tác cần tìm
NHAU = "Công ty CP Phúc Thịnh Phát"             # công ty khác, tên gần giống
KHAC = ["Công ty TNHH Bao bì Kim Thịnh", "Công ty TNHH Thương mại Phúc Lộc",
        "Công ty CP In ấn Tân Việt", "Công ty TNHH Điện máy Gia Phú",
        "Công ty CP Giấy An Khang", "Công ty TNHH Vận tải Bắc Nam",
        "Công ty TNHH Nội thất Minh Châu"]
HANG = ["giấy in A4", "mực in laser", "bìa hồ sơ", "thùng carton",
        "bàn làm việc", "ghế xoay", "máy hủy tài liệu", "kệ hồ sơ"]
TINH = ["Hà Nội", "Bắc Ninh", "Hải Phòng", "Đà Nẵng", "Bình Dương",
        "TP.HCM", "Cần Thơ"]
CHU_DE = ["đối chiếu công nợ", "thay đổi lịch giao hàng",
          "điều chỉnh đơn giá", "đề nghị thanh toán", "lịch nghỉ Tết"]
FONT = "fonts/BeVietnamPro-Regular.ttf"


def tien(so):
    return f"{so:,}".replace(",", ".")


def ngay(nam):
    return f"{rng.randint(1, 28):02d}/{rng.randint(1, 12):02d}/{nam}"


def gan_kieu(cac_o, kieu):
    """Chọn ngẫu nhiên (seed cố định) file nào được cài kiểu viết nào."""
    chon = rng.sample(cac_o, len(kieu))
    return dict(zip(chon, kieu))


# ---------------------------------------------------------------- Word
def ghi_docx(duong_dan, cac_doan):
    """File .docx tối giản: một file ZIP chứa vài file XML."""
    than = ""
    for doan in cac_doan:                       # mỗi đoạn = các mẩu (run)
        manh = "".join(
            "<w:r>" + ("<w:rPr><w:b/></w:rPr>" if dam else "")
            + f'<w:t xml:space="preserve">{escape(chu)}</w:t></w:r>'
            for chu, dam in doan)
        than += f"<w:p>{manh}</w:p>"
    ns = "http://schemas.openxmlformats.org/"
    with zipfile.ZipFile(duong_dan, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", (
            f'<Types xmlns="{ns}package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/'
            'vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/word/document.xml" ContentType="'
            'application/vnd.openxmlformats-officedocument.'
            'wordprocessingml.document.main+xml"/></Types>'))
        z.writestr("_rels/.rels", (
            f'<Relationships xmlns="{ns}package/2006/relationships">'
            f'<Relationship Id="rId1" Type="{ns}officeDocument/2006/'
            'relationships/officeDocument" Target="word/document.xml"/>'
            '</Relationships>'))
        z.writestr("word/document.xml", (
            f'<w:document xmlns:w="{ns}wordprocessingml/2006/main">'
            f"<w:body>{than}</w:body></w:document>"))


def hop_dong(nam, so, kieu):
    tinh = rng.choice(TINH)
    ben_b = {"lien": DICH, "tach": DICH, "hoa": DICH.upper(),
             "phat": NHAU}.get(kieu, rng.choice(KHAC))
    dong_b = [("Bên B (Bên bán): ", True), (ben_b, False)]
    if kieu == "tach":                          # Word cắt chữ thành 2 mẩu
        cat = ben_b.index("Phúc Thịnh") + rng.randint(1, 9)
        dong_b = [("Bên B (Bên bán): ", True), (ben_b[:cat], False),
                  (ben_b[cat:], False)]
    doan = [[("HỢP ĐỒNG MUA BÁN HÀNG HÓA", True)],
            [(f"Số: {so:03d}/{nam}/HĐMB-LV", False)],
            [("Căn cứ Bộ luật Dân sự 2015 và nhu cầu của hai bên.", False)],
            [(f"Hôm nay, ngày {ngay(nam)}, tại {tinh}, chúng tôi gồm:",
              False)],
            [("Bên A (Bên mua): ", True), (CTY + " (tên giả định)", False)],
            dong_b,
            [(f"Điều 1. Bên B cung cấp {rng.randint(5, 400)} đơn vị "
              f"{rng.choice(HANG)} theo đơn đặt hàng kèm theo.", False)],
            [(f"Điều 2. Tổng giá trị hợp đồng là "
              f"{tien(rng.randint(8, 900) * 100_000)} đồng.", False)],
            [(f"Điều 3. Giao hàng tại kho Bên A ở {tinh} trước ngày "
              f"{ngay(nam)}.", False)],
            [("Điều 4. Thanh toán chuyển khoản trong 30 ngày.", False)]]
    if kieu == "lien" and rng.random() < 0.5:   # nhắc thêm lần thứ hai
        doan.append([(f"Điều 5. Mọi thông báo gửi về {DICH} theo địa chỉ "
                      "ghi ở trên.", False)])
    doan.append([("ĐẠI DIỆN BÊN A          ĐẠI DIỆN BÊN B", True)])
    return doan


# ---------------------------------------------------------------- PDF
def ghi_pdf(duong_dan, cac_trang):
    pdf = FPDF()                                # A4 dọc
    pdf.add_font("BeVietnam", "", FONT)
    pdf.set_margins(20, 20)
    for trang in cac_trang:
        pdf.add_page()
        pdf.set_font("BeVietnam", "", 11)
        for dong in trang:
            pdf.cell(0, 7, dong, new_x="LMARGIN", new_y="NEXT")
    pdf.output(str(duong_dan))


def cong_van(nam, so, kieu):
    tinh = rng.choice(TINH)
    gui = {"lien": DICH, "hoa": DICH.upper()}.get(kieu)
    if kieu == "xuong_dong":
        gui = "Quý đối tác"
    gui = gui or rng.choice(KHAC)
    if kieu == "hoa":
        dong_gui = f"KÍNH GỬI: {gui}"
    else:
        dong_gui = f"Kính gửi: {gui}"
    trang1 = [CTY.upper() + " (TÊN GIẢ ĐỊNH)",
              f"Số: {so:03d}/{nam}/CV-LV",
              f"V/v: {rng.choice(CHU_DE)}",
              f"{tinh}, ngày {ngay(nam)}", "", dong_gui, "",
              f"Căn cứ hợp đồng số {rng.randint(1, 40):03d}/{nam}/HĐMB-LV, "
              f"{CTY} xin thông báo",
              "nội dung như sau. Đề nghị quý công ty xem xét và phản hồi",
              f"trước ngày {ngay(nam)}. Trân trọng cảm ơn.", "",
              "Nơi nhận: như trên; lưu văn thư."]
    trang = [trang1]
    if kieu == "xuong_dong" or rng.random() < 0.25:   # có trang 2
        trang2 = ["PHỤ LỤC KÈM CÔNG VĂN", "",
                  f"1. Số dư công nợ đến {ngay(nam)}: "
                  f"{tien(rng.randint(5, 500) * 1_000_000)} đồng."]
        if kieu == "xuong_dong":                # tên bị ngắt xuống dòng
            trang2 += ["2. Lam Viên đề nghị Công ty TNHH Vật tư Phúc",
                       "Thịnh xác nhận số dư trên trong vòng 10 ngày."]
        trang.append(trang2)
    return trang


def ban_scan(duong_dan, nam, co_nhac):
    """PDF chỉ chứa ẢNH chụp trang giấy, không có lớp chữ."""
    anh = Image.new("L", (1240, 1754), 246)
    ve = ImageDraw.Draw(anh)
    chu = ImageFont.truetype(FONT, 30)
    dong = [CTY.upper(), f"Biên bản giao nhận hàng năm {nam}", "",
            "Bên giao: " + (DICH if co_nhac else rng.choice(KHAC)),
            "Bên nhận: " + CTY, f"Ngày giao: {ngay(nam)}",
            f"Hàng hóa: {rng.choice(HANG)}, đủ số lượng."]
    for i, d in enumerate(dong):
        ve.text((110, 150 + i * 58), d, fill=40, font=chu)
    pdf = FPDF()
    pdf.add_page()
    pdf.image(anh, x=0, y=0, w=210, h=297)
    pdf.output(str(duong_dan))


# ---------------------------------------------------------------- Excel
def bang_ke(duong_dan, nam, kieu):
    ghi = {"lien": DICH, "hoa": "CTY PHÚC THỊNH", "phat": NHAU,
           "nfd": unicodedata.normalize("NFD", DICH),
           "khong_dau": "Cty Phuc Thinh"}.get(kieu)
    wb = Workbook()
    wb.remove(wb.active)
    thang_dau = rng.choice([1, 4, 7, 10])
    o_ghi = []
    for t in range(thang_dau, thang_dau + rng.randint(1, 3)):
        ws = wb.create_sheet(f"Tháng {t}")
        ws.append(["Ngày", "Số chứng từ", "Nhà cung cấp", "Nội dung",
                   "Số tiền"])
        for k in range(rng.randint(8, 15)):
            ws.append([f"{rng.randint(1, 28):02d}/{t:02d}/{nam}",
                       f"PC{rng.randint(1, 999):03d}", rng.choice(KHAC),
                       f"Thanh toán {rng.choice(HANG)}",
                       rng.randint(5, 900) * 10_000])
            o_ghi.append(ws.cell(ws.max_row, 3))
    if ghi:
        for o in rng.sample(o_ghi, rng.randint(1, 3)):
            o.value = ghi
    wb.save(duong_dan)


# ---------------------------------------------------------------- tạo kho
shutil.rmtree(GOC, ignore_errors=True)
o_word = [(n, s) for n in NAM for s in range(1, 41)]
o_pdf = [(n, s) for n in NAM for s in range(1, 37)]
o_excel = [(n, s) for n in NAM for s in range(1, 37)]
kieu_word = gan_kieu(o_word, ["lien"] * 7 + ["tach"] * 8 + ["hoa"] * 3
                     + ["phat"] * 2)
kieu_pdf = gan_kieu(o_pdf, ["lien"] * 6 + ["xuong_dong"] * 5 + ["hoa"] * 3)
kieu_excel = gan_kieu(o_excel, ["lien"] * 6 + ["nfd"] * 5 + ["hoa"] * 3
                      + ["phat"] * 2 + ["khong_dau"] * 2)
dap_an = {}
dem = Counter()

for (nam, so) in o_word:
    p = GOC / str(nam) / "Hop_dong" / f"HD_{nam}_{so:03d}.docx"
    p.parent.mkdir(parents=True, exist_ok=True)
    kieu = kieu_word.get((nam, so))
    ghi_docx(p, hop_dong(nam, so, kieu))
    dem["docx"] += 1
    if kieu:
        dap_an[p.relative_to(GOC).as_posix()] = kieu

for (nam, so) in o_pdf:
    p = GOC / str(nam) / "Cong_van" / f"CV_{nam}_{so:03d}.pdf"
    p.parent.mkdir(parents=True, exist_ok=True)
    kieu = kieu_pdf.get((nam, so))
    ghi_pdf(p, cong_van(nam, so, kieu))
    dem["pdf"] += 1
    if kieu:
        dap_an[p.relative_to(GOC).as_posix()] = kieu

for (nam, so) in o_excel:
    p = GOC / str(nam) / "Chung_tu" / f"BK_{nam}_{so:03d}.xlsx"
    p.parent.mkdir(parents=True, exist_ok=True)
    kieu = kieu_excel.get((nam, so))
    bang_ke(p, nam, kieu)
    dem["xlsx"] += 1
    if kieu:
        dap_an[p.relative_to(GOC).as_posix()] = kieu

# 4 bản scan (2 bản có nhắc Phúc Thịnh), 3 file định dạng cũ, 1 file hỏng
for k, (nam, co_nhac) in enumerate([(2024, True), (2024, False),
                                    (2025, True), (2025, False)], start=1):
    p = GOC / str(nam) / "Cong_van" / f"Scan_BBGN_{nam}_{k:02d}.pdf"
    ban_scan(p, nam, co_nhac)
    dem["scan"] += 1
    dap_an[p.relative_to(GOC).as_posix()] = "scan_co" if co_nhac \
        else "scan_khong"
for ten in ["2024/Hop_dong/HD_cu_2021_004.doc",
            "2024/Hop_dong/HD_cu_2022_019.doc",
            "2024/Chung_tu/BK_cu_2022_012.xls"]:
    (GOC / ten).write_bytes(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
                            + rng.randbytes(4000))
    dem["cu"] += 1
    dap_an[ten] = "cu"
hong = GOC / "2025/Hop_dong/HD_2025_041.docx"     # file chép dở, bị cụt
hong.write_bytes((GOC / "2025/Hop_dong/HD_2025_040.docx").read_bytes()[:700])
dem["docx"] += 1
dap_an[hong.relative_to(GOC).as_posix()] = "hong"
Path("dap_an.json").write_text(json.dumps(dap_an, ensure_ascii=False,
                                          indent=1))

tong = sum(dem.values())
k = Counter(dap_an.values())
co = sum(k[x] for x in ["lien", "tach", "hoa", "xuong_dong", "nfd"])
print(f"Đã tạo {GOC}/: {tong} file trong {len(NAM)} năm "
      f"({NAM[0]}–{NAM[-1]}), dữ liệu giả lập")
print(f"  Word .docx : {dem['docx']} file (1 file bị hỏng)")
print(f"  PDF        : {dem['pdf'] + dem['scan']} file "
      f"({dem['scan']} bản scan, không có lớp chữ)")
print(f"  Excel .xlsx: {dem['xlsx']} file")
print(f"  Định dạng cũ .doc, .xls: {dem['cu']} file")
print("Đáp án cài sẵn (dap_an.json):")
print(f"  Nhắc \"Phúc Thịnh\" trong phần chữ: {co} file")
print(f"    viết bình thường {k['lien']} · Word tách mẩu {k['tach']}"
      f" · IN HOA {k['hoa']}")
print(f"    PDF ngắt xuống dòng {k['xuong_dong']}"
      f" · Excel mã dấu tách rời (NFD) {k['nfd']}")
print(f"  Chỉ có \"Phúc Thịnh Phát\" (công ty khác): {k['phat']} file")
print(f"  Gõ không dấu \"Phuc Thinh\": {k['khong_dau']} file")
print(f"  Bản scan có nhắc Phúc Thịnh: {k['scan_co']} file")
