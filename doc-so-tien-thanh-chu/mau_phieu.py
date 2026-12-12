"""Vẽ phiếu chi MẪU MINH HỌA ra PDF (không phải biểu mẫu chính thức)."""
from fpdf import FPDF

from doc_so import dinh_dang

CONG_TY = "CÔNG TY TNHH MẪU MINH HỌA (tên giả định)"
GHI_CHU = "Mẫu minh họa tạo bằng Python, không phải biểu mẫu chính thức"
KY_TEN = ["Người lập phiếu", "Kế toán", "Người nhận tiền"]


def noi_dung(p):
    """Các dòng của phiếu, dùng chung cho PDF và bản xem trước HTML."""
    return [("Người nhận tiền", p["Người nhận"]),
            ("Bộ phận", p["Bộ phận"]),
            ("Lý do chi", p["Lý do chi"]),
            ("Số tiền", f"{dinh_dang(p['Số tiền'])} đồng"),
            ("Bằng chữ", p["Số tiền bằng chữ"])]


def tao_pdf():
    """PDF khổ A5 nằm ngang, nhúng phông Be Vietnam Pro (giấy phép OFL)."""
    pdf = FPDF(orientation="L", format=(148, 210))   # A5 nằm ngang
    pdf.add_font("BeVietnam", "", "fonts/BeVietnamPro-Regular.ttf")
    pdf.add_font("BeVietnam", "B", "fonts/BeVietnamPro-Bold.ttf")
    pdf.set_auto_page_break(False)
    pdf.set_margins(14, 12)
    return pdf


def ve_phieu(pdf, p):
    """Vẽ một phiếu chi lên một trang mới."""
    pdf.add_page()
    pdf.rect(8, 8, 194, 132)                         # khung phiếu
    pdf.set_font("BeVietnam", "B", 10)
    pdf.cell(130, 6, CONG_TY)
    pdf.cell(0, 6, f"Số: {p['Số phiếu']}", align="R", new_x="LMARGIN",
             new_y="NEXT")
    pdf.set_font("BeVietnam", "B", 22)
    pdf.cell(0, 14, "PHIẾU CHI", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("BeVietnam", "", 10)
    d = p["Ngày"]
    pdf.cell(0, 6, f"Ngày {d:%d} tháng {d:%m} năm {d:%Y}", align="C",
             new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("BeVietnam", "", 8)
    pdf.set_text_color(170, 40, 40)
    pdf.cell(0, 5, GHI_CHU, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0)
    pdf.ln(4)
    for nhan, gia_tri in noi_dung(p):           # nhãn đậm, nội dung thường
        pdf.set_font("BeVietnam", "B", 11)
        pdf.cell(36, 8, f"{nhan}:")
        pdf.set_font("BeVietnam", "", 11)
        pdf.multi_cell(0, 8, gia_tri, align="L", new_x="LMARGIN",
                       new_y="NEXT")
    pdf.set_y(112)
    pdf.set_font("BeVietnam", "B", 10)
    for ten in KY_TEN:                               # ba ô ký tên
        pdf.cell(182 / 3, 6, ten, align="C")
    pdf.ln(6)
    pdf.set_font("BeVietnam", "", 8)
    for ten in KY_TEN:
        pdf.cell(182 / 3, 5, "(ký, ghi rõ họ tên)", align="C")
