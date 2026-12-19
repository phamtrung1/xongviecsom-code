"""Cách ngây thơ: mở document.xml như văn bản thường, rồi replace từng ô.
Chạy thử để thấy 4 lỗi hay gặp, sau đó tự kiểm tra các file vừa tạo."""
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

from openpyxl import load_workbook

with zipfile.ZipFile("mau_quyet_dinh.docx") as z:
    cac_phan = {n: z.read(n) for n in z.namelist()}
mau = cac_phan["word/document.xml"].decode("utf-8")
tieu_de, *dong = list(load_workbook("danh_sach.xlsx")["Khen thưởng"]
                      .iter_rows(values_only=True))
Path("thu_ngay_tho").mkdir(exist_ok=True)
for hang in dong:
    xml = mau
    for cot, gia_tri in zip(tieu_de, hang):
        xml = xml.replace("{{" + cot + "}}", str(gia_tri))   # thay thẳng
    ten = Path("thu_ngay_tho") / f"{hang[1]}.docx"            # đặt tên theo Mã NV
    with zipfile.ZipFile(ten, "w") as z:
        for n, noi_dung in cac_phan.items():
            z.writestr(n, xml if n == "word/document.xml" else noi_dung)

# Tự kiểm tra kết quả
files = sorted(Path("thu_ngay_tho").glob("*.docx"))
hong, sot, gio, none = [], 0, 0, 0
for f in files:
    xml = zipfile.ZipFile(f).read("word/document.xml").decode("utf-8")
    try:
        ET.fromstring(xml)
    except ET.ParseError:
        hong.append(f.name)
    sot += "{{" in xml
    gio += "00:00:00" in xml
    none += "None" in xml
n = len(files)
print(f"{len(dong)} dòng Excel -> chỉ có {n} file (dòng trùng Mã NV ghi đè)")
print(f"  File còn sót ô {{{{...}}}} chưa thay:     {sot}/{n}")
print(f"  File hỏng XML (Word sẽ báo lỗi khi mở): {len(hong)}/{n}")
print(f"  Ngày ký thành '2026-12-26 00:00:00':  {gio}/{n}")
print(f"  Họ tên trống thành chữ 'None':        {none}/{n}")
x = zipfile.ZipFile(files[0]).read("word/document.xml").decode("utf-8")
print(f"Trích {files[0].name}:")
for doan in re.findall(r"<w:p>.*?</w:p>", x):
    chu = "".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", doan))
    if chu.startswith(("Số:", "Điều 2")):
        print("  " + " ".join(chu.split()))
