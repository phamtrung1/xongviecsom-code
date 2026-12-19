"""Tạo 3 file mẫu Word (.docx) chỉ bằng thư viện chuẩn của Python.
Ngoài đời, bạn soạn mẫu ngay trong Word và gõ các ô {{Tên cột}}; mình tạo
bằng code để ai chạy lại cũng được đúng file này. Mẫu chỉ để minh họa,
không phải biểu mẫu chính thức. Ô {{Danh hiệu}} và {{Số tiền}} được cố ý
cắt thành 2 đoạn (run), giống chuyện Word hay làm khi bạn sửa giữa chừng."""
import zipfile
from xml.sax.saxutils import escape

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>"""
RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""
DOC_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""
STYLES = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles {W}><w:docDefaults><w:rPrDefault><w:rPr>
<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>
<w:sz w:val="26"/></w:rPr></w:rPrDefault><w:pPrDefault><w:pPr>
<w:spacing w:after="80" w:line="300" w:lineRule="auto"/></w:pPr></w:pPrDefault>
</w:docDefaults></w:styles>"""


def doan(*runs, giua=False, dam=False, nghieng=False):
    """Một đoạn văn. Mỗi phần tử của runs là chữ, hoặc (chữ, "b") để in đậm."""
    xml = "<w:p>" + ('<w:pPr><w:jc w:val="center"/></w:pPr>' if giua else "")
    for r in runs:
        chu, kieu = (r, "") if isinstance(r, str) else r
        rpr = ("<w:b/>" if dam or "b" in kieu else "") + ("<w:i/>" if nghieng else "")
        xml += (f"<w:r>{'<w:rPr>' + rpr + '</w:rPr>' if rpr else ''}"
                f'<w:t xml:space="preserve">{escape(chu)}</w:t></w:r>')
    return xml + "</w:p>"


def luu(ten, cac_doan):
    body = "".join(cac_doan) + (
        '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" '
        'w:right="1134" w:bottom="1134" w:left="1701" w:header="0" '
        'w:footer="0" w:gutter="0"/></w:sectPr>')
    doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           f"<w:document {W}><w:body>{body}</w:body></w:document>")
    with zipfile.ZipFile(ten, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CONTENT_TYPES)
        z.writestr("_rels/.rels", RELS)
        z.writestr("word/_rels/document.xml.rels", DOC_RELS)
        z.writestr("word/styles.xml", STYLES)
        z.writestr("word/document.xml", doc)
    print(f"  {ten:<22}{len(cac_doan):>3} đoạn")


CONG_TY = "CÔNG TY TNHH THƯƠNG MẠI HẢI ĐĂNG (tên giả định)"
QUOC_HIEU = [doan("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", giua=True, dam=True),
             doan("Độc lập – Tự do – Hạnh phúc", giua=True, dam=True)]
GHI_CHU = doan("Mẫu minh họa, không phải biểu mẫu chính thức.",
               giua=True, nghieng=True)


def quyet_dinh(o_chuc_vu="{{Chức vụ}}"):
    return [doan(CONG_TY, dam=True), *QUOC_HIEU,
            doan("Số: {{Số QĐ}}/QĐ-HĐ", "        TP. Hồ Chí Minh, {{Ngày ký}}"),
            doan("QUYẾT ĐỊNH", giua=True, dam=True),
            doan("Về việc khen thưởng cá nhân năm 2026", giua=True, dam=True),
            doan("GIÁM ĐỐC CÔNG TY", giua=True, dam=True),
            doan("Căn cứ Điều lệ và Quy chế khen thưởng của Công ty;"),
            doan("Xét đề nghị của Trưởng {{Phòng ban}},"),
            doan("QUYẾT ĐỊNH:", giua=True, dam=True),
            doan(("Điều 1. ", "b"), "Khen thưởng {{Danh xưng}} {{Họ tên}}, "
                 f"mã nhân viên {{{{Mã NV}}}}, {o_chuc_vu}, {{{{Phòng ban}}}}, "
                 "danh hiệu “", ("{{Danh ", "b"), ("hiệu}}", "b"), "”."),
            doan(("Điều 2. ", "b"), "Mức thưởng: {{Số ", ("tiền}} đồng", ""),
                 ", chi từ quỹ khen thưởng của Công ty."),
            doan(("Điều 3. ", "b"), "Phòng Hành chính – Nhân sự, Phòng Kế toán"
                 " và cá nhân có tên tại Điều 1 chịu trách nhiệm thi hành"
                 " Quyết định này."),
            doan("GIÁM ĐỐC", giua=True, dam=True),
            doan("(Ký, ghi rõ họ tên, đóng dấu)", giua=True, nghieng=True),
            GHI_CHU]


print("Đã tạo mẫu Word:")
luu("mau_quyet_dinh.docx", quyet_dinh())
luu("mau_go_nham.docx", quyet_dinh("{{Chức danh}}"))   # gõ nhầm tên ô
luu("mau_thu_moi.docx", [
    doan(CONG_TY, dam=True), *QUOC_HIEU,
    doan("THƯ MỜI", giua=True, dam=True),
    doan("Kính gửi: {{Danh xưng}} {{Họ tên}} – {{Chức vụ}}, {{Đơn vị}}"),
    doan("Công ty trân trọng kính mời {{Danh xưng}} đến dự Hội nghị khách"
         " hàng năm 2026."),
    doan("Thời gian: 8 giờ 30, ngày 09/01/2027."),
    doan("Địa điểm: Hội trường tầng 3, số 12 đường Số 7, TP. Hồ Chí Minh"
         " (địa chỉ giả định)."),
    doan("Vị trí bàn: số {{Bàn số}}. Mã khách mời: {{Mã KM}}."),
    doan("Rất hân hạnh được đón tiếp!"),
    doan("GIÁM ĐỐC", giua=True, dam=True), GHI_CHU])
