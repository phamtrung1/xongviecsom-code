"""Khung báo cáo PDF khổ A4: đầu trang, chân trang, ô chỉ số, bảng nhiều trang."""
from fpdf import FPDF
from fpdf.enums import TableCellFillMode
from fpdf.fonts import FontFace

from cau_hinh import CONG_TY, GHI_CHU, KHACH_HANG, KY, MAU_CHINH


class BaoCao(FPDF):
    def __init__(self):
        super().__init__(format="A4")
        self.add_font("BVP", "", "fonts/BeVietnamPro-Regular.ttf")
        self.add_font("BVP", "B", "fonts/BeVietnamPro-Bold.ttf")
        self.set_margins(15, 20, 15)
        self.set_auto_page_break(True, margin=18)
        self.set_title(f"Báo cáo giao hàng {KY}")
        self.set_author(CONG_TY)
        self.set_subject(f"Gửi {KHACH_HANG}")

    def header(self):                      # tự chạy mỗi khi sang trang mới
        if self.page_no() == 1:
            return
        self.set_y(10)
        self.set_font("BVP", "", 8)
        self.set_text_color(120)
        self.cell(0, 5, f"{CONG_TY}  ·  Báo cáo giao hàng {KY}")
        self.line(15, 16, 195, 16)
        self.set_text_color(0)
        self.set_y(20)

    def footer(self):                      # tự chạy ở cuối mỗi trang
        self.set_y(-13)
        self.set_font("BVP", "", 8)
        self.set_text_color(120)
        self.cell(0, 5, GHI_CHU)
        self.set_x(15)
        self.cell(0, 5, f"Trang {self.page_no()}/{{nb}}", align="R")

    def tieu_de_muc(self, ten):
        """Tiêu đề một mục, đồng thời tạo dấu trang (bookmark) trong PDF."""
        if self.get_y() > 235:             # gần cuối trang: sang trang mới
            self.add_page()
        self.start_section(ten)
        self.set_font("BVP", "B", 14)
        self.set_text_color(*MAU_CHINH)
        self.cell(0, 9, ten, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0)
        self.ln(1)

    def o_chi_so(self, cac_o):
        """Hàng ô chỉ số: mỗi ô một con số lớn và một nhãn nhỏ."""
        rong, y = 180 / len(cac_o), self.get_y()
        for i, (gia_tri, nhan) in enumerate(cac_o):
            x = 15 + i * rong
            self.set_fill_color(238, 243, 248)
            self.rect(x + 1, y, rong - 2, 24, style="F")
            self.set_xy(x + 1, y + 3)
            self.set_font("BVP", "B", 16)
            self.cell(rong - 2, 9, gia_tri, align="C")
            self.set_xy(x + 1, y + 13)
            self.set_font("BVP", "", 8.5)
            self.cell(rong - 2, 6, nhan, align="C")
        self.set_y(y + 30)

    def bang(self, tieu_de, dong, rong_cot, can_le):
        """Bảng tự xuống trang; dòng tiêu đề được lặp lại ở đầu mỗi trang."""
        self.set_font("BVP", "", 9)
        kieu_tieu_de = FontFace(emphasis="BOLD", color=(255, 255, 255),
                                fill_color=MAU_CHINH)
        with self.table(col_widths=rong_cot, text_align=can_le,
                        headings_style=kieu_tieu_de, line_height=6.5,
                        cell_fill_color=(242, 245, 249),
                        cell_fill_mode=TableCellFillMode.ROWS) as t:
            for d in [tieu_de, *dong]:
                hang = t.row()
                for o in d:
                    hang.cell(str(o))
        self.ln(4)
