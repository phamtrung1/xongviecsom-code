"""Xuất dữ liệu thật cho hình ảnh trong video: bảng kết quả, cây thư mục và
bản xem trước HTML của phiếu đầu tiên (cùng nội dung với file PDF)."""
import base64
import csv
import html
import json
from pathlib import Path

from openpyxl import load_workbook

from doc_so import dinh_dang
from mau_phieu import CONG_TY, GHI_CHU, KY_TEN, noi_dung

ws = load_workbook("phieu_chi_co_chu.xlsx")["Phiếu chi"]
tieu_de, *dong = list(ws.iter_rows(values_only=True))
phieu = [dict(zip(tieu_de, d)) for d in dong]

# 1) Bảng kết quả: 5 phiếu đầu + 2 phiếu có ô "bẫy"
chon = phieu[:5] + [p for p in phieu if p["Số phiếu"] in ("PC-009", "PC-014")]
with open("bang_ket_qua.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Phiếu · số tiền", "Cột mới: Số tiền bằng chữ"])
    for p in chon:
        w.writerow([f"{p['Số phiếu']} · {dinh_dang(p['Số tiền'])}",
                    p["Số tiền bằng chữ"]])

# 2) Cây thư mục trước / sau khi chạy (liệt kê file thật)
pdfs = [f.name for f in sorted(Path("phieu_chi_pdf").glob("*.pdf"))]
sau = ["phieu_chi_co_chu.xlsx", "in_mot_lan.pdf", "phieu_chi_pdf/"]
sau += [f"├── {n}" for n in pdfs[:7]]
sau += [f"│   … thêm {len(pdfs) - 8} file", f"└── {pdfs[-1]}"]
truoc = ["phieu_chi.xlsx", "doc_so.py", "mau_phieu.py", "in_phieu_chi.py",
         "fonts/", "├── BeVietnamPro-Regular.ttf",
         "├── BeVietnamPro-Bold.ttf", "└── OFL.txt"]
Path("cay_thu_muc.json").write_text(
    json.dumps({"before": truoc, "after": sau}, ensure_ascii=False))

# 3) Bản xem trước HTML của phiếu đầu tiên, nhúng đúng phông dùng trong PDF
def phong(ten, dam):
    b64 = base64.b64encode(Path(f"fonts/{ten}").read_bytes()).decode()
    return (f"@font-face{{font-family:BVP;font-weight:{dam};"
            f"src:url(data:font/ttf;base64,{b64})}}")


p = next(p for p in phieu if p["Số phiếu"] == "PC-001")
d = p["Ngày"]
e = html.escape
dong_html = "".join(f"<div class=n>{e(n)}:</div><div>{e(str(v))}</div>"
                    for n, v in noi_dung(p))
ky_html = "".join(f"<div>{e(t)}<small>(ký, ghi rõ họ tên)</small></div>"
                  for t in KY_TEN)
css = (phong("BeVietnamPro-Regular.ttf", 400)
       + phong("BeVietnamPro-Bold.ttf", 700) + """
html,body{margin:0;background:#E6EAEF}
body{font-family:BVP,sans-serif;color:#151515}
.phieu{box-sizing:border-box;width:1180px;height:820px;margin:40px auto;
 background:#fff;border:3px solid #222;padding:34px 54px;position:relative}
.dau{display:flex;justify-content:space-between;font-weight:700;font-size:25px}
h1{text-align:center;font-size:62px;margin:18px 0 4px;letter-spacing:2px}
.ngay{text-align:center;font-size:25px}
.ghi{text-align:center;font-size:19px;color:#AA2828;margin-top:6px}
.dong{display:grid;grid-template-columns:270px 1fr;row-gap:14px;
 font-size:29px;margin-top:30px}
.dong .n{font-weight:700}
.ky{position:absolute;left:54px;right:54px;bottom:70px;display:flex}
.ky div{flex:1;text-align:center;font-weight:700;font-size:25px}
.ky small{display:block;font-weight:400;font-size:19px;margin-top:4px}""")
trang = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<style>{css}</style></head><body><div class="phieu">
<div class="dau"><span>{e(CONG_TY)}</span>
<span>Số: {e(p['Số phiếu'])}</span></div>
<h1>PHIẾU CHI</h1>
<div class="ngay">Ngày {d:%d} tháng {d:%m} năm {d:%Y}</div>
<div class="ghi">{e(GHI_CHU)}</div>
<div class="dong">{dong_html}</div>
<div class="ky">{ky_html}</div>
</div></body></html>"""
Path("xem_truoc_phieu.html").write_text(trang, encoding="utf-8")
print(f"bang_ket_qua.csv: {len(chon)} dòng, cay_thu_muc.json: {len(pdfs)} PDF")
print(f"xem_truoc_phieu.html: {p['Số phiếu']}, {dinh_dang(p['Số tiền'])} đồng")
