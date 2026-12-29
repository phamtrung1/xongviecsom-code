"""Cách làm hay gặp lần đầu: vòng lặp cell() in bảng, không lo chuyện sang trang."""
from pathlib import Path

from fpdf import FPDF
from pypdf import PdfReader

from so_lieu import doc_du_lieu, tinh_so_lieu

df, _, _ = doc_du_lieu()
tre = tinh_so_lieu(df)[3]                      # danh sách đơn trễ hạn

pdf = FPDF(format="A4")
pdf.add_font("BVP", "", "fonts/BeVietnamPro-Regular.ttf")
pdf.add_page()
pdf.set_font("BVP", "", 9)
rong = [36, 44, 34, 34, 32]
for chu, w in zip(["Mã vận đơn", "Tỉnh nhận", "Hạn giao", "Ngày giao",
                   "Trễ"], rong):
    pdf.cell(w, 7, chu, border=1)              # dòng tiêu đề: in một lần
pdf.ln()
for r in tre.itertuples():
    for chu, w in zip([r.ma, r.tinh, f"{r.han:%d/%m/%Y}",
                       f"{r.ngay_giao:%d/%m/%Y}", f"{r.tre} ngày"], rong):
        pdf.cell(w, 7, chu, border=1)
    pdf.ln()
Path("bao_cao").mkdir(exist_ok=True)
pdf.output("bao_cao/ban_ngay_tho.pdf")

trang = PdfReader("bao_cao/ban_ngay_tho.pdf").pages
thieu = [i for i, p in enumerate(trang, 1)
         if "Mã vận đơn" not in p.extract_text()]
print(f"ban_ngay_tho.pdf: {len(trang)} trang, không số trang, không đầu trang")
print(f"Trang không có dòng tiêu đề bảng: {thieu}")
print(f"Người đọc trang {thieu[0]} trở đi phải lật lại trang 1 để biết cột nào"
      " là gì")
