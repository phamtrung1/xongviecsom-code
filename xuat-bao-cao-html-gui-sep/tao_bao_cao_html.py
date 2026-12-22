"""Đọc file Excel, dựng báo cáo HTML, rồi tự kiểm tra lại file vừa ghi.

Cách chạy: python tao_bao_cao_html.py [đường dẫn file Excel]
"""
import sys
from html.parser import HTMLParser
from pathlib import Path

from chi_so import LoiDuLieu, doc_excel, tinh, so_vn
from dung_html import dung_html

file_excel = sys.argv[1] if len(sys.argv) > 1 else \
    "du_lieu/ban_hang_T10_T11_2026.xlsx"


class DoHtml(HTMLParser):
    """Đọc ngược file HTML: đếm tài nguyên ngoài, cộng tiền từng nhân viên."""

    def __init__(self):
        super().__init__()
        self.ngoai = 0
        self.co_viewport = False
        self.tien_nv = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "link", "iframe", "img"):
            self.ngoai += 1
        if a.get("href", "").startswith(("http", "//")):
            self.ngoai += 1
        if tag == "meta" and a.get("name") == "viewport":
            self.co_viewport = True
        if "data-vnd" in a:
            self.tien_nv.append(int(a["data-vnd"]))


try:
    don, muc_tieu = doc_excel(file_excel)
except LoiDuLieu as loi:
    print(f"LỖI trong {file_excel}:")
    print(f"  {loi}")
    print("Không tạo báo cáo. Hãy sửa file rồi chạy lại.")
    sys.exit(1)

print(f"Đọc {Path(file_excel).name}: {len(don)} dòng đơn hàng, "
      f"{len(muc_tieu)} nhân viên")
cs = tinh(don, muc_tieu, "2026-11")
print(f"Tháng 11/2026: {cs['so_don']} đơn, {so_vn(cs['tong'])} đ")

html = dung_html(cs, Path(file_excel).name)
ra = Path("bao_cao_T11_2026.html")
ra.write_text(html, encoding="utf-8")
kb = f"{ra.stat().st_size / 1024:.1f}".replace(".", ",")
print(f"Đã ghi {ra.name} ({kb} KB, 1 file duy nhất)")

# Tự kiểm tra: đọc ngược chính file HTML vừa ghi
doc = DoHtml()
doc.feed(ra.read_text(encoding="utf-8"))
print(f"Kiểm tra: tài nguyên bên ngoài (link, script, ảnh): {doc.ngoai}")
print("Kiểm tra: có thẻ viewport cho điện thoại: "
      + ("có" if doc.co_viewport else "KHÔNG"))
khop = sum(doc.tien_nv) == cs["tong"]
print(f"Kiểm tra: cộng {len(doc.tien_nv)} dòng nhân viên trong HTML = "
      f"{so_vn(sum(doc.tien_nv))} đ -> "
      + ("khớp tổng Excel" if khop else "LỆCH, dừng lại"))
if not khop or doc.ngoai or not doc.co_viewport:
    sys.exit(1)
