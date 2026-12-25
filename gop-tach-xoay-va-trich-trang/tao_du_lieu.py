"""Tạo dữ liệu mẫu TỔNG HỢP (seed cố định) cho video gộp, tách, xoay, trích PDF.

- du_lieu/de_nghi_thanh_toan/: 14 giấy đề nghị thanh toán, mỗi file 1-3 trang,
  cộng thêm 1 file tải trùng "(1)" và 1 file bị đặt mật khẩu.
- du_lieu/bang_ke_T11.xlsx: bảng kê thứ tự hồ sơ (kế toán lập trong Excel).
- du_lieu/scan_ho_so_nhan_su.pdf: một file "scan" gộp hồ sơ của 6 nhân viên,
  có trang bị nạp lệch (nằm ngang) và một trang bị lộn ngược.
- du_lieu/tach_trang.csv và tach_trang_sai.csv: kế hoạch tách theo nhân viên.
Tên công ty, tên người, số tiền đều là giả định.
"""
import csv
import random
import shutil
from pathlib import Path

from fpdf import FPDF
from openpyxl import Workbook
from pypdf import PdfReader, PdfWriter

from pdf_chung import FONT_DAM, FONT_THUONG, bo_dau, so_vn

random.seed(2026)
CONG_TY = "CÔNG TY TNHH THƯƠNG MẠI MINH AN (tên giả định)"
GOC = Path("du_lieu")
DNTT = GOC / "de_nghi_thanh_toan"
shutil.rmtree(GOC, ignore_errors=True)
shutil.rmtree("ket_qua", ignore_errors=True)
DNTT.mkdir(parents=True)

NHA_CUNG_CAP = [
    ("Văn phòng phẩm Hồng Hà", "VPP", "Giấy in, bút, kẹp tài liệu"),
    ("Nước uống Suối Mát", "Nuoc", "Nước bình 20 lít tháng 11"),
    ("Điện lực khu vực (giả định)", "Dien", "Tiền điện văn phòng"),
    ("Viễn thông Sao Việt", "Internet", "Cước internet, điện thoại"),
    ("Vận tải Phú Gia", "VanChuyen", "Vận chuyển hàng đi Đà Nẵng"),
    ("In ấn Ánh Dương", "InAn", "In catalogue, danh thiếp"),
    ("Vệ sinh Sạch Xanh", "VeSinh", "Dịch vụ vệ sinh văn phòng"),
    ("Bảo trì máy lạnh Bắc Nam", "MayLanh", "Bảo dưỡng 6 máy lạnh"),
    ("Phần mềm Kế Toán Nhanh", "PhanMem", "Gia hạn phần mềm kế toán"),
    ("Thiết bị Tin học Gia Phát", "MayTinh", "Mua 2 bàn phím, 1 ổ cứng"),
    ("Nhà hàng Hương Quê", "TiepKhach", "Tiếp khách đối tác"),
    ("Bảo vệ Toàn Tâm", "BaoVe", "Dịch vụ bảo vệ tháng 11"),
    ("Chuyển phát Tín Tốc", "ChuyenPhat", "Gửi chứng từ, hợp đồng"),
    ("Cho thuê văn phòng Lam Sơn", "ThueVP", "Tiền thuê văn phòng"),
]


def pdf_moi():
    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(False)
    pdf.add_font("BV", "", FONT_THUONG)
    pdf.add_font("BV", "B", FONT_DAM)
    return pdf


def dau_trang(pdf):
    pdf.set_font("BV", "B", 11)
    pdf.cell(0, 7, CONG_TY, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("BV", "", 9)
    pdf.set_text_color(190, 30, 30)
    pdf.cell(0, 5, "Mẫu minh họa - dữ liệu giả lập, không phải chứng từ thật",
             new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(6)


def trang_de_nghi(pdf, so, ncc, noi_dung, tien, ngay, so_trang):
    pdf.add_page()
    dau_trang(pdf)
    pdf.set_font("BV", "B", 18)
    pdf.cell(0, 11, "GIẤY ĐỀ NGHỊ THANH TOÁN", align="C",
             new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("BV", "", 11)
    pdf.cell(0, 7, f"Số: {so}    Ngày: {ngay}", align="C",
             new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)
    for nhan, gia_tri in [("Đơn vị nhận tiền", ncc), ("Nội dung", noi_dung),
                          ("Số tiền", f"{so_vn(tien)} đồng"),
                          ("Kèm theo", f"{so_trang - 1} trang bảng kê")]:
        pdf.set_font("BV", "B", 12)
        pdf.cell(45, 9, nhan + ":")
        pdf.set_font("BV", "", 12)
        pdf.cell(0, 9, gia_tri, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(20)
    pdf.set_font("BV", "B", 11)
    for ten in ("Người đề nghị", "Kế toán", "Giám đốc duyệt"):
        pdf.cell(63, 7, ten, align="C")


def trang_bang_ke(pdf, so, k, n, tien, ngang=False):
    pdf.add_page(orientation="L" if ngang else "P")
    dau_trang(pdf)
    pdf.set_font("BV", "B", 14)
    pdf.cell(0, 9, f"BẢNG KÊ CHI TIẾT KÈM ĐỀ NGHỊ {so} (trang {k}/{n})",
             new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("BV", "", 11)
    con_lai = tien
    for dong in range(1, 6):
        mot_phan = con_lai if dong == 5 else round(tien / 5, -3)
        con_lai -= mot_phan
        pdf.cell(0, 8, f"{dong}. Khoản mục {dong:02d} ........ {so_vn(mot_phan)} đ",
                 new_x="LMARGIN", new_y="NEXT")


# ---- 1) 14 giấy đề nghị thanh toán + bảng kê Excel
bang_ke = []
for stt, (ncc, ma, noi_dung) in enumerate(NHA_CUNG_CAP, start=1):
    so = f"DNTT-11-{stt:03d}"
    so_trang = random.choice([1, 2, 2, 3])
    if stt == 5:                       # file 5 có bảng kê khổ ngang (hợp lệ)
        so_trang = max(so_trang, 2)
    tien = random.randrange(800, 46000) * 1000
    ngay = f"{random.randint(3, 28):02d}/11/2026"
    pdf = pdf_moi()
    trang_de_nghi(pdf, so, ncc, noi_dung, tien, ngay, so_trang)
    for k in range(1, so_trang):
        trang_bang_ke(pdf, so, k, so_trang - 1, tien, ngang=(stt == 5))
    ten_file = f"DNTT_{stt}_{ma}.pdf"
    pdf.output(str(DNTT / ten_file))
    bang_ke.append([stt, so, ncc, noi_dung, tien, ten_file, so_trang])

# File số 9: nhà cung cấp gửi bản có mật khẩu
khoa = PdfWriter(clone_from=DNTT / bang_ke[8][5])
khoa.encrypt(user_password="2611", algorithm="RC4-128")
khoa.write(DNTT / bang_ke[8][5])
# File số 5 bị tải về hai lần từ email: thêm bản "(1)" trùng nội dung
shutil.copy(DNTT / bang_ke[4][5], DNTT / "DNTT_5_VanChuyen (1).pdf")

so = Workbook()
ws = so.active
ws.title = "Bảng kê"
ws.append(["STT", "Số đề nghị", "Nhà cung cấp", "Nội dung", "Số tiền",
           "Tên file"])
for dong in bang_ke:
    ws.append(dong[:6])
so.save(GOC / "bang_ke_T11.xlsx")

# ---- 2) File scan hồ sơ nhân sự: 6 người ghép liền trong một file
NHAN_VIEN = [("NV021", "Nguyễn Thị Thu Hà"), ("NV022", "Trần Quốc Bảo"),
             ("NV023", "Lê Hoàng Yến"), ("NV024", "Phạm Đức Thịnh"),
             ("NV025", "Đỗ Minh Châu"), ("NV026", "Vũ Thanh Tùng")]
pdf = pdf_moi()
ke_hoach, trang_hien_tai = [], 0
for ma, ten in NHAN_VIEN:
    giay = ["Sơ yếu lý lịch"] + ["Hợp đồng lao động"] * random.choice([2, 3])
    giay += ["Bản sao CCCD"] * random.choice([0, 1])
    tu = trang_hien_tai + 1
    for k, loai in enumerate(giay, start=1):
        pdf.add_page()
        dau_trang(pdf)
        pdf.set_font("BV", "B", 16)
        pdf.cell(0, 10, f"HỒ SƠ NHÂN SỰ {ma}", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("BV", "", 12)
        pdf.cell(0, 8, f"Họ tên: {ten}", new_x="LMARGIN", new_y="NEXT")
        pdf.cell(0, 8, f"Giấy tờ: {loai} (trang {k}/{len(giay)} của hồ sơ)",
                 new_x="LMARGIN", new_y="NEXT")
        trang_hien_tai += 1
    ke_hoach.append([ma, ten, tu, trang_hien_tai])
tam = GOC / "_tam.pdf"
pdf.output(str(tam))

scan = PdfWriter(clone_from=tam)
tong = len(scan.pages)
nam_ngang = sorted(random.sample(range(2, tong + 1), 3))
lon_nguoc = random.choice([t for t in range(2, tong + 1) if t not in nam_ngang])
for so_trang in nam_ngang:            # nạp giấy lệch: nội dung quay 90 độ
    scan.pages[so_trang - 1].rotate(90).transfer_rotation_to_content()
scan.pages[lon_nguoc - 1].rotate(180).transfer_rotation_to_content()
scan.write(GOC / "scan_ho_so_nhan_su.pdf")
tam.unlink()

cot = ["Mã NV", "Họ tên", "Từ trang", "Đến trang"]
with open(GOC / "tach_trang.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows([cot] + ke_hoach)
sai = [list(d) for d in ke_hoach]
sai[2][2] -= 1                         # gõ nhầm: NV023 bắt đầu sớm 1 trang
sai[4][3] -= 1                         # gõ nhầm: NV025 kết thúc sớm 1 trang
with open(GOC / "tach_trang_sai.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows([cot] + sai)

# ---- Tóm tắt
import fpdf, openpyxl, pandas, pypdf  # noqa: E401  (chỉ để in phiên bản)
tong_dntt = sum(d[6] for d in bang_ke)
print(f"pypdf {pypdf.__version__} · fpdf2 {fpdf.__version__} · pandas"
      f" {pandas.__version__} · openpyxl {openpyxl.__version__}")
print(f"Seed 2026 · {CONG_TY}")
print(f"de_nghi_thanh_toan/: {len(list(DNTT.glob('*.pdf')))} file PDF")
print(f"  {len(bang_ke)} đề nghị trong bảng kê, tổng {tong_dntt} trang,"
      f" tổng tiền {so_vn(sum(d[4] for d in bang_ke))} đ")
print(f"  Bẫy: {bang_ke[8][5]} có mật khẩu")
print("        DNTT_5_VanChuyen (1).pdf là bản tải trùng")
print(f"        {bang_ke[4][5]} có trang bảng kê khổ ngang")
print(f"scan_ho_so_nhan_su.pdf: {tong} trang, {len(NHAN_VIEN)} nhân viên")
print(f"  Trang nằm ngang (nạp lệch): {', '.join(map(str, nam_ngang))}")
print(f"  Trang lộn ngược: {lon_nguoc}")
print("tach_trang.csv: kế hoạch tách đúng ·"
      " tach_trang_sai.csv: có 2 chỗ gõ nhầm")
for ma, ten, tu, den in ke_hoach:
    print(f"  {ma} {ten:<20} trang {tu:>2}-{den:<2} -> {bo_dau(ten)}")
