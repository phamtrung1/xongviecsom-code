"""Mở lại file PDF bằng pypdf và đối chiếu từng con số với file Excel gốc."""
from pypdf import PdfReader

from cau_hinh import FILE_PDF
from so_lieu import doc_du_lieu, pt, so, tinh_so_lieu

doc = PdfReader(FILE_PDF)
chu = [p.extract_text() for p in doc.pages]
n = len(chu)
print(f"{FILE_PDF}: {n} trang")
print(f"Tiêu đề: {doc.metadata.title}")
print(f"Tác giả: {doc.metadata.author}")
print("Dấu trang (bookmark) trong PDF:")
for muc in doc.outline:
    print(f"  trang {doc.get_destination_page_number(muc) + 1}: {muc.title}")

df, _, _ = doc_du_lieu()                       # tính lại từ Excel gốc
kpi, theo_tinh, _, tre, hoan = tinh_so_lieu(df)
print("Đối chiếu trang 1 với Excel:")
for nhan, gia_tri in [("Vận đơn", so(kpi["tong"])),
                      ("Giao thành công", pt(kpi["thanh_cong"])),
                      ("Giao đúng hạn", pt(kpi["dung_han"])),
                      ("Tổng cước", so(kpi["cuoc"]))]:
    ket_qua = "khớp" if gia_tri in chu[0] else "KHÔNG KHỚP"
    print(f"  {nhan:<16}{gia_tri:>12}  {ket_qua}")
toan_bo = "\n".join(chu)
co_ma = sum(m in toan_bo for m in [*tre["ma"], *hoan["ma"]])
print(f"Mã vận đơn trễ và hoàn có trong PDF: {co_ma}/{len(tre) + len(hoan)}")
pl = [t for t in chu if "Phụ lục" in t or "Mã vận đơn" in t]
co_tieu_de = sum("Mã vận đơn" in t for t in pl)
print(f"Trang phụ lục có dòng tiêu đề bảng: {co_tieu_de}/{len(pl)}")
dung = sum(f"Trang {i}/{n}" in t for i, t in enumerate(chu, 1))
print(f"Trang có chân trang 'Trang x/{n}': {dung}/{n}")
