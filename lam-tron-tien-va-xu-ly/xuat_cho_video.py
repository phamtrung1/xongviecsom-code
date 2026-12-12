"""Đọc lại file Excel kết quả và xuất dữ liệu thật cho hình trong video:
bảng so sánh, bảng kiểm tổng (CSV), cây thư mục (JSON), bảng kết quả (HTML)."""
import csv
import html
import json
from fractions import Fraction
from pathlib import Path

from openpyxl import load_workbook

from phan_bo import doc_bang, lam_tron, vn

tong, dong = doc_bang()
ws = load_workbook("phan_bo_xong.xlsx")["Phân bổ"]
ket_qua = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
w = [Fraction(str(d[2])) for d in dong]
thuong = [lam_tron(Fraction(tong) * x / sum(w)) for x in w]
chia = [r[3] for r in ket_qua]
khac = [i for i in range(len(dong)) if thuong[i] != chia[i]]


def dt(x):
    return f"{x:g}".replace(".", ",")


# 1) Bảng so sánh: ưu tiên các dòng hai cách ra khác nhau
chon = (khac + [i for i in range(len(dong)) if i not in khac])[:7]
with open("bang_so_sanh.csv", "w", newline="", encoding="utf-8") as f:
    cw = csv.writer(f)
    cw.writerow(["Đơn vị", "m2", "Tròn từng dòng", "Phát phần dư"])
    for i in sorted(chon):
        cw.writerow([dong[i][1].replace("Chi nhánh ", ""), dt(dong[i][2]),
                     vn(thuong[i]), vn(chia[i])])

# 2) Bảng kiểm tổng
with open("bang_kiem_tong.csv", "w", newline="", encoding="utf-8") as f:
    cw = csv.writer(f)
    cw.writerow(["Cách làm", "Tổng (đồng)", "Lệch (đồng)"])
    cw.writerow(["Tổng cần chia", vn(tong), "0"])
    cw.writerow(["Tròn từng dòng", vn(sum(thuong)), f"{sum(thuong) - tong:+d}"])
    cw.writerow(["Phát phần dư", vn(sum(chia)), f"{sum(chia) - tong}"])

# 3) Cây thư mục trước / sau
truoc = sorted(p.name for p in Path(".").glob("*.py"))
sau = sorted(p.name for p in Path(".").glob("*.xlsx"))
Path("cay_thu_muc.json").write_text(json.dumps(
    {"before": truoc, "after": sau}, ensure_ascii=False))

# 4) Bảng kết quả HTML (không phải giao diện Excel)
dong_html = ""
for i, r in enumerate(ket_qua):
    lop = " class='cam'" if i in khac else ""
    dong_html += (f"<tr{lop}><td>{html.escape(r[1])}</td>"
                  f"<td>{dt(r[2])}</td><td>{vn(thuong[i])}</td>"
                  f"<td>{vn(r[3])}</td></tr>")
dong_html += (f"<tr class='tong'><td>Tổng</td><td></td><td>{vn(sum(thuong))}"
              f"</td><td>{vn(sum(chia))}</td></tr>")
trang = f"""<!doctype html><html lang="vi"><meta charset="utf-8"><style>
body{{margin:0;width:1280px;height:760px;overflow:hidden;background:#fff;
font-family:Arial,Helvetica,sans-serif;color:#1d2b26}}
h1{{font-size:32px;margin:16px 30px 2px}}
p{{font-size:21px;margin:0 30px 10px;color:#55655f}}
table{{border-collapse:collapse;margin:0 30px;width:1220px}}
th{{background:#1F6F54;color:#fff;font-size:22px;padding:6px 10px}}
td{{font-size:23px;padding:4px 12px;border-bottom:1px solid #d9e2dd;
text-align:right}} td:first-child{{text-align:left}}
tr.cam td{{background:#FFE699}} tr.tong td{{font-weight:700;
border-top:3px solid #1F6F54}}</style>
<h1>Bảng kết quả: chia {vn(tong)} đồng cho {len(dong)} chi nhánh</h1>
<p>Dữ liệu giả lập · vàng: hai cách làm ra số khác nhau ·
tổng cần chia {vn(tong)}</p>
<table><tr><th>Đơn vị</th><th>m2</th><th>Tròn từng dòng</th>
<th>Phát phần dư</th></tr>{dong_html}</table>"""
Path("bang_ket_qua.html").write_text(trang, encoding="utf-8")

print("Đã đọc lại phan_bo_xong.xlsx")
print(f"  Số dòng hai cách ra khác nhau: {len(khac)}/{len(dong)}")
print(f"  Tổng tròn từng dòng: {vn(sum(thuong))} (lệch {sum(thuong) - tong:+d})")
print(f"  Tổng phát phần dư  : {vn(sum(chia))} (lệch {sum(chia) - tong})")
print("Đã xuất: bang_so_sanh.csv, bang_kiem_tong.csv, cay_thu_muc.json,")
print("  bang_ket_qua.html")
