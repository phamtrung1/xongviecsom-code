"""Vẽ báo giá PDF khổ A4 bằng fpdf2, phông Be Vietnam Pro (giấy phép OFL)."""
from fpdf import FPDF
from fpdf.fonts import FontFace

from cau_hinh import (MAU_CHINH, MAU_NHAT, MIEN_PHI_GIAO_TU, SHOP)
from doc_du_lieu import dinh_dang

COT = [("STT", 10, "C"), ("Mã SP", 17, "C"), ("Tên sản phẩm", 63, "L"),
       ("ĐVT", 13, "C"), ("SL", 12, "R"), ("Đơn giá", 30, "R"),
       ("Thành tiền", 35, "R")]                  # tổng 180 mm = khổ in


def ghi_chu(bg):
    return [f"Báo giá có hiệu lực đến hết ngày {bg['han']:%d/%m/%Y}.",
            "Miễn phí giao hàng cho đơn từ "
            f"{dinh_dang(MIEN_PHI_GIAO_TU)} đồng (sau chiết khấu).",
            "Dữ liệu minh họa: tên shop và khách hàng là tên giả định."]


def dong_tong(bg):
    """Các dòng tổng tiền, dùng chung cho PDF và bản xem trước HTML."""
    dong = [("Tạm tính", dinh_dang(bg["tam_tinh"]))]
    if bg["pct"]:
        dong.append((f"Chiết khấu {bg['pct']}%",
                     "-" + dinh_dang(bg["chiet_khau"])))
    dong.append(("Phí giao hàng", dinh_dang(bg["phi_giao"])
                 if bg["phi_giao"] else "Miễn phí"))
    return dong


class BaoGiaPDF(FPDF):
    def __init__(self, so):
        super().__init__(format="A4")
        self.so = so
        self.add_font("BeVietnam", "", "fonts/BeVietnamPro-Regular.ttf")
        self.add_font("BeVietnam", "B", "fonts/BeVietnamPro-Bold.ttf")
        self.set_margins(15, 15)
        self.set_auto_page_break(True, margin=20)
        self.set_title(f"Báo giá {so}")

    def header(self):                     # tự chạy ở đầu MỖI trang
        self.set_fill_color(*MAU_CHINH)
        self.rect(0, 0, 210, 30, style="F")
        self.set_text_color(255)
        self.set_xy(15, 8)
        self.set_font("BeVietnam", "B", 18)
        self.cell(110, 9, SHOP["ten"])
        self.cell(0, 9, "BÁO GIÁ", align="R", new_x="LMARGIN", new_y="NEXT")
        self.set_font("BeVietnam", "", 9)
        self.cell(110, 6, SHOP["mo_ta"])
        self.cell(0, 6, f"Số: {self.so}", align="R")
        self.set_text_color(0)
        self.set_y(38)

    def footer(self):                     # tự chạy ở cuối MỖI trang
        self.set_y(-14)
        self.set_font("BeVietnam", "", 8)
        self.set_text_color(110)
        self.cell(0, 5, f"{SHOP['lien_he']}   ·   Trang {self.page_no()}"
                  "/{nb}", align="C")


def ve_bao_gia(pdf, bg):
    pdf.add_page()
    thong_tin = [("Kính gửi:", bg["khach"], "Ngày lập:", f"{bg['ngay']:%d/%m/%Y}"),
                 ("Nơi giao:", bg["noi_giao"], "Hiệu lực đến:",
                  f"{bg['han']:%d/%m/%Y}")]
    for nhan1, gt1, nhan2, gt2 in thong_tin:
        pdf.set_font("BeVietnam", "B", 10)
        pdf.cell(22, 7, nhan1)
        pdf.set_font("BeVietnam", "", 10)
        pdf.cell(93, 7, gt1)
        pdf.set_font("BeVietnam", "B", 10)
        pdf.cell(28, 7, nhan2)
        pdf.set_font("BeVietnam", "", 10)
        pdf.cell(0, 7, gt2, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    pdf.set_font("BeVietnam", "", 9.5)
    pdf.set_draw_color(205, 215, 218)
    tieu_de = FontFace(emphasis="BOLD", color=(255, 255, 255),
                       fill_color=MAU_CHINH)
    with pdf.table(col_widths=[c[1] for c in COT],
                   text_align=[c[2] for c in COT], line_height=7,
                   headings_style=tieu_de, repeat_headings=1,
                   cell_fill_color=MAU_NHAT, cell_fill_mode="ROWS",
                   borders_layout="HORIZONTAL_LINES") as bang:
        hang = bang.row()
        for ten, _, _ in COT:
            hang.cell(ten)
        for stt, d in enumerate(bg["dong"], 1):
            hang = bang.row()
            for o in (stt, d["ma"], d["ten"], d["dvt"], d["sl"],
                      dinh_dang(d["gia"]), dinh_dang(d["thanh_tien"])):
                hang.cell(str(o))

    pdf.ln(5)
    if pdf.will_page_break(60):           # không để khối tổng bị cắt đôi
        pdf.add_page()
    for nhan, gia_tri in dong_tong(bg):
        pdf.set_x(110)
        pdf.set_font("BeVietnam", "", 10)
        pdf.cell(45, 7, nhan)
        pdf.cell(40, 7, gia_tri, align="R", new_x="LMARGIN", new_y="NEXT")
    pdf.set_x(110)
    pdf.set_fill_color(*MAU_CHINH)
    pdf.set_text_color(255)
    pdf.set_font("BeVietnam", "B", 12)
    pdf.cell(45, 10, " TỔNG CỘNG", fill=True)
    pdf.cell(40, 10, f"{dinh_dang(bg['tong'])} đ ", align="R", fill=True,
             new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0)

    pdf.ln(8)
    pdf.set_font("BeVietnam", "B", 10)
    pdf.cell(0, 6, "Ghi chú", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("BeVietnam", "", 9)
    for dong in ghi_chu(bg):
        pdf.cell(0, 5.5, f"- {dong}", new_x="LMARGIN", new_y="NEXT")
