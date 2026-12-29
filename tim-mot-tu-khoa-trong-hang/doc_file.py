"""Lấy chữ ra từ file Word (.docx), PDF và Excel (.xlsx).

Mỗi hàm trả về lần lượt từng cặp (vị trí, đoạn chữ) để báo cho người dùng
biết từ khóa nằm ở đoạn nào, trang nào, ô nào.
"""
import xml.etree.ElementTree as ET
import zipfile

from openpyxl import load_workbook
from pypdf import PdfReader

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


class KhongCoChu(Exception):
    """PDF không có lớp chữ (thường là bản scan, chỉ có ảnh)."""


def doc_docx(duong_dan):
    with zipfile.ZipFile(duong_dan) as z:       # .docx thực chất là file ZIP
        goc = ET.fromstring(z.read("word/document.xml"))
    for so, doan in enumerate(goc.iter(W + "p"), start=1):
        chu = "".join(t.text or "" for t in doan.iter(W + "t"))  # ghép mẩu
        if chu.strip():
            yield f"đoạn {so}", chu


def doc_pdf(duong_dan):
    co_chu = False
    for so, trang in enumerate(PdfReader(duong_dan).pages, start=1):
        chu = trang.extract_text() or ""
        if chu.strip():
            co_chu = True
            yield f"trang {so}", chu
    if not co_chu:
        raise KhongCoChu("PDF không có lớp chữ (bản scan?)")


def doc_xlsx(duong_dan):
    wb = load_workbook(duong_dan, data_only=True)  # lấy giá trị, không lấy
    for ws in wb.worksheets:                       # công thức
        for hang in ws.iter_rows():
            for o in hang:
                if o.value is not None:
                    yield f"{ws.title}!{o.coordinate}", str(o.value)


DOC_FILE = {".docx": doc_docx, ".pdf": doc_pdf, ".xlsx": doc_xlsx}
LOAI = {".docx": "Word", ".pdf": "PDF", ".xlsx": "Excel"}
DINH_DANG_CU = {".doc": "Word đời cũ (.doc)", ".xls": "Excel đời cũ (.xls)"}
