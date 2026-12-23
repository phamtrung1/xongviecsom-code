"""Mở lại hai file PDF bằng pypdf: khổ giấy, số trang, và mỗi nhãn có đúng
mã đơn, đúng SĐT như bảng đối chiếu hay không."""
import csv

from pypdf import PdfReader


def mm(pt):
    return round(float(pt) * 25.4 / 72)


bang = list(csv.DictReader(open("doi_chieu.csv", encoding="utf-8")))
for ten in ("nhan_A6.pdf", "nhan_4_tren_A4.pdf"):
    pdf = PdfReader(ten)
    hop = pdf.pages[0].mediabox
    print(f"{ten}: {len(pdf.pages)} trang, khổ "
          f"{mm(hop.width)} x {mm(hop.height)} mm")

a6 = PdfReader("nhan_A6.pdf")
khop = 0
for trang, dong in zip(a6.pages, bang):
    chu = trang.extract_text().replace(" ", "")
    khop += dong["Mã đơn"] in chu and dong["SĐT"] in chu
print(f"Nhãn có đúng mã đơn và SĐT: {khop}/{len(bang)}")

a4_chu = "".join(t.extract_text() for t in PdfReader("nhan_4_tren_A4.pdf").pages)
co_mat = sum(dong["Mã đơn"] in a4_chu for dong in bang)
print(f"Mã đơn có mặt trong bản A4: {co_mat}/{len(bang)}")
print("Chữ đọc lại từ nhãn 1:")
for dong in a6.pages[0].extract_text().splitlines()[2:16]:
    print("  " + dong)
