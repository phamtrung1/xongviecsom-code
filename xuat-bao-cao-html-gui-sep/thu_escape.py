"""Thử vì sao tên khách có ký tự đặc biệt phải được escape khi dựng HTML."""
from html import escape
from html.parser import HTMLParser


class LayChu(HTMLParser):
    """Gom phần chữ mà trình đọc HTML nhìn thấy (bỏ qua thẻ)."""

    def __init__(self):
        super().__init__()
        self.chu = ""

    def handle_data(self, data):
        self.chu += data


for ten in ["Đại lý Tân Phú <chi nhánh 2>", "Gia dụng Hòa & Bình"]:
    for cach, doan in (("dán thẳng", ten), ("escape", escape(ten))):
        may_doc = LayChu()
        may_doc.feed(f"<p>{doan}</p>")
        dung = "đủ chữ" if may_doc.chu == ten else "MẤT CHỮ"
        print(f"{cach:<10}| {doan}")
        print(f"          -> thấy: {may_doc.chu!r}  [{dung}]")
