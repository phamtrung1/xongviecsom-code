"""Mở lại từng file .docx vừa tạo để kiểm tra, không tin vào lời in ra:
XML đọc được, không còn ô {{...}}, số file khớp nhật ký."""
import re
import sys
import textwrap
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

from openpyxl import load_workbook

thu_muc = sys.argv[1]
WT = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t"


def cac_doan(f):                     # chữ của từng đoạn văn trong file Word
    goc = ET.fromstring(zipfile.ZipFile(f).read("word/document.xml"))
    return ["".join(t.text or "" for t in p.iter(WT))
            for p in goc.iter(WT[:-1] + "p")]


files = sorted(Path(thu_muc).glob("*.docx"))
loi, sot, cach = [], [], []
for f in files:
    try:
        doan = cac_doan(f)
    except (ET.ParseError, zipfile.BadZipFile) as e:
        loi.append(f"{f.name}: {e}")
        continue
    if re.search(r"\{\{|\}\}", "\n".join(doan)):
        sot.append(f.name)
    if any("  " in d for d in doan if d.startswith(("Điều 1", "Kính gửi"))):
        cach.append(f.name)
nk = load_workbook(f"nhat_ky_{thu_muc}.xlsx").active
da_tao = [r[1] for r in nk.iter_rows(min_row=2, values_only=True)
          if r[2] == "ĐÃ TẠO"]
print(f"{thu_muc}/: {len(files)} file .docx, nhật ký ghi {len(da_tao)} file")
print(f"  Khớp tên với nhật ký:   {sorted(da_tao) == [f.name for f in files]}")
print(f"  File hỏng XML:          {len(loi)}")
print(f"  File còn sót ô {{{{...}}}}:  {len(sot)}")
print(f"  Tên người thừa dấu cách: {len(cach)}")
mau = [f for f in files if "Kinh doanh & Marketing" in "".join(cac_doan(f))]
for f in (files[0], mau[0]) if mau else files[:1]:
    print(f"Trích {f.name}:")
    for d in cac_doan(f):
        if d.startswith(("Số:", "Điều 1", "Điều 2", "Kính gửi")):
            for dong in textwrap.wrap(" ".join(d.split()), 74):
                print("  " + dong)
