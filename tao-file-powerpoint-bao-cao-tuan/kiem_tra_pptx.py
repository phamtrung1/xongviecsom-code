"""Mở lại file .pptx vừa tạo để kiểm tra, rồi xuất dữ liệu cho hình ảnh.

Chỉ kiểm tra được cấu trúc file và số liệu trong file; việc mở bằng
PowerPoint thật nằm ngoài phạm vi script này.
"""
import base64
import csv
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import pandas as pd

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
FILE_PPTX = (sys.argv[1] if len(sys.argv) > 1 else
             max(Path(".").glob("bao_cao_tuan_*.pptx"),
                 key=lambda p: int(re.findall(r"\d+", p.stem)[0])).name)
z = zipfile.ZipFile(FILE_PPTX)
print(f"Mở lại {FILE_PPTX}: {len(z.namelist())} phần trong file zip")

# 1) Zip không hỏng, mọi file XML đều đọc được
loi_zip = z.testzip()
xml_loi = []
for ten in z.namelist():
    if ten.endswith((".xml", ".rels")):
        try:
            ET.fromstring(z.read(ten))
        except ET.ParseError:
            xml_loi.append(ten)
print(f"Zip: {'đủ' if loi_zip is None else 'HỎNG ' + loi_zip} | "
      f"XML lỗi cú pháp: {len(xml_loi)}")

# 2) Mọi liên kết nội bộ (rels) đều trỏ tới phần có thật
thieu = 0
for ten in z.namelist():
    if ten.endswith(".rels"):
        goc = Path(ten).parent.parent
        for r in ET.fromstring(z.read(ten)):
            dich = (goc / r.get("Target")).as_posix()
            dich = re.sub(r"[^/]+/\.\./", "", dich)
            if dich not in z.namelist():
                thieu += 1
print(f"Liên kết nội bộ trỏ vào phần không tồn tại: {thieu}")

# 3) Đếm slide, bảng, hình; lấy lại chữ trên từng slide
so_slide = len([n for n in z.namelist()
                if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)])
chu = {}
bang = {}
for k in range(1, so_slide + 1):
    goc = ET.fromstring(z.read(f"ppt/slides/slide{k}.xml"))
    chu[k] = [t.text for t in goc.iter(f"{A}t") if t.text]
    bang[k] = [[
        "".join(t.text or "" for t in o.iter(f"{A}t")) for o in hang]
        for hang in [tr.findall(f"{A}tc") for tr in goc.iter(f"{A}tr")]]
so_bang = sum(1 for b in bang.values() if b)
so_hinh = len([n for n in z.namelist() if n.startswith("ppt/media/")])
print(f"Slide: {so_slide} | bảng thật: {so_bang} | hình: {so_hinh}")

# 4) Đối chiếu doanh thu trên slide 2 với tính lại độc lập từ file Excel
tuan = int(re.findall(r"\d+", FILE_PPTX)[0])
bd = pd.read_excel("du_lieu/don_hang_Q4_2026.xlsx")
tuan_cua_dong = bd["Ngày"].dt.isocalendar().week
tinh_lai = bd.loc[(tuan_cua_dong == tuan) & (bd["Trạng thái"] == "Hoàn thành"),
                  "Doanh thu"].sum() / 1e6
tren_slide = float(chu[2][2].replace(".", "").replace(",", "."))
khop = round(tinh_lai, 1) == tren_slide
so_vn = f"{tinh_lai:.1f}".replace(".", ",")
print(f"Slide 2 ghi {chu[2][2]} triệu | tính lại từ Excel {so_vn} triệu"
      f" -> {'khớp' if khop else 'LỆCH'}")
tong_kenh = sum(float(r[2].replace(".", "").replace(",", "."))
                for r in bang[4][1:])
print(f"Tổng 4 kênh ở slide 4: {f'{tong_kenh:.1f}'.replace('.', ',')} triệu"
      f" -> {'khớp' if abs(tong_kenh - tren_slide) < 0.5 else 'LỆCH'}")

# 5) Xuất dữ liệu cho hình trong video
kenh = bang[4]
with open("bang_kenh.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows(kenh)
cot = [{"label": r[0], "value": round(float(r[2].replace(".", "")
                                             .replace(",", ".")))}
       for r in kenh[1:]]
Path("cot_kenh.json").write_text(json.dumps(cot, ensure_ascii=False))
anh = [n for n in z.namelist() if n.startswith("ppt/media/")][0]
b64 = base64.b64encode(z.read(anh)).decode()


def hang_html(r):
    return "<tr>" + "".join(
        f"<td{'' if j == 0 else ' class=so'}>{o}</td>"
        for j, o in enumerate(r)) + "</tr>"


the = [(chu[2][1 + 3 * k], chu[2][2 + 3 * k]) for k in range(4)]
html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<style>
body {{ margin: 0; background: #F3F6F4; color: #18261F;
        font-family: "Helvetica Neue", Arial, sans-serif; }}
.khung {{ padding: 30px 44px; }}
h1 {{ font-size: 34px; margin: 0 0 18px; }}
.so-lieu {{ display: flex; gap: 16px; margin-bottom: 18px; }}
.o {{ flex: 1; background: #fff; border-radius: 14px; padding: 14px 20px;
      border: 1px solid #DCE5E0; }}
.o b {{ display: block; font-size: 34px; color: #1E6B52; }}
.o span {{ font-size: 19px; color: #56665E; }}
.hai-cot {{ display: flex; gap: 20px; align-items: flex-start; }}
.the {{ flex: 1; background: #fff; border-radius: 14px; padding: 14px 20px;
        border: 1px solid #DCE5E0; }}
h2 {{ font-size: 22px; margin: 2px 0 8px; }}
img {{ width: 100%; }}
table {{ border-collapse: collapse; font-size: 20px; width: 100%; }}
th {{ text-align: right; color: #56665E; padding: 6px; font-weight: 600;
      border-bottom: 2px solid #DCE5E0; }}
th:first-child, td:first-child {{ text-align: left; }}
td {{ padding: 8px 6px; border-bottom: 1px solid #EDF1EF; }}
.so {{ text-align: right; }}
</style></head><body><div class="khung">
<h1>Bảng kết quả: {chu[1][0]} (đọc lại từ file .pptx)</h1>
<div class="so-lieu">{"".join(
    f'<div class="o"><b>{so}</b><span>{nh}</span></div>' for nh, so in the)}
</div>
<div class="hai-cot">
<div class="the"><h2>{chu[3][0]}</h2>
<img src="data:image/png;base64,{b64}"></div>
<div class="the"><h2>{chu[4][0]}</h2><table>
<tr>{"".join(f"<th>{c}</th>" for c in kenh[0])}</tr>
{"".join(hang_html(r) for r in kenh[1:])}</table></div>
</div></div></body></html>"""
Path("tom_tat.html").write_text(html, encoding="utf-8")

# 6) Cây thư mục sau khi chạy
cac_pptx = sorted(p.name for p in Path(".").glob("bao_cao_tuan_*.pptx"))
Path("cay_thu_muc.json").write_text(json.dumps({
    "before": ["bao-cao-tuan/", "├── du_lieu/", "│   └── don_hang_Q4_2026.xlsx",
               "├── ghi_pptx.py       ghi file .pptx",
               "├── bieu_do.py        vẽ biểu đồ",
               "└── tao_bao_cao.py    script chính"],
    "after": ["bao-cao-tuan/", "├── du_lieu/", "│   └── don_hang_Q4_2026.xlsx",
              "├── ghi_pptx.py", "├── bieu_do.py", "├── tao_bao_cao.py"]
    + [f"{'└' if i == len(cac_pptx) - 1 else '├'}── {n}"
       for i, n in enumerate(cac_pptx)]}, ensure_ascii=False, indent=1))
print("Đã xuất: bang_kenh.csv, cot_kenh.json, tom_tat.html, cay_thu_muc.json")
