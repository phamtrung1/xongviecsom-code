"""Đọc lại file Excel báo cáo, xuất dữ liệu thật cho hình ảnh trong video:
bảng kết quả (CSV, HTML), biểu đồ (JSON) và cây thư mục (JSON)."""
import csv
import html
import json
from pathlib import Path

import pandas as pd

from cong_cu_excel import so_vn

FILE = "bao_cao_3_nguon.xlsx"
wb = pd.read_excel(FILE, sheet_name=None)
print(f"Đọc lại {FILE}:")
for ten, bang in wb.items():
    print(f"  {ten:<10}{len(bang):>2} dòng, tổng {so_vn(int(bang['Tổng tiền'].sum())):>12} đồng")

# 1) Bảng kết quả: 2 dòng đầu của mỗi sheet
kq = [[f"{ten} · {r.iloc[0]}", so_vn(int(r["Tổng tiền"]))]
      for ten, bang in wb.items() for _, r in bang.head(2).iterrows()]
with open("ket_qua.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Sheet · nhóm", "Tổng tiền (đồng)"])
    w.writerows(kq)
print(f"Bảng kết quả ({len(kq)} dòng, 2 dòng đầu mỗi sheet):")
for a, b in kq:
    print(f"  {a:<26}{b:>12}")

# 2) Biểu đồ: doanh thu theo chi nhánh, đơn vị triệu đồng
dt = wb["Doanh thu"]
json.dump([{"label": r["Chi nhánh"], "value": round(int(r["Tổng tiền"]) / 1e6, 1)}
           for _, r in dt.iterrows()],
          open("doanh_thu_chi_nhanh.json", "w", encoding="utf-8"),
          ensure_ascii=False)
cap = [f"{r.iloc[0]} {int(r['Tổng tiền']) / 1e6:.1f}".replace(".", ",")
       for _, r in dt.iterrows()]
print("Biểu đồ doanh thu theo chi nhánh (triệu đồng):")
for a, b in zip(cap[::2], cap[1::2]):
    print(f"  {a:<20}{b}")

# 3) Cây thư mục trước và sau khi chạy (kiểm tra file có thật)
csvs = ["doanh_thu.csv", "chi_phi.csv", "nhap_kho.csv"]
for n in csvs + ["cong_cu_excel.py", "dung_ham.py", "kiem_thu.py", FILE]:
    assert Path(n if n.endswith((".py", ".xlsx")) else f"du_lieu/{n}").exists(), n
truoc = ["du_lieu/", "├── doanh_thu.csv", "├── chi_phi.csv", "└── nhap_kho.csv"]
sau = ["cong_cu_excel.py", "dung_ham.py", "kiem_thu.py", FILE] + truoc
Path("cay_thu_muc.json").write_text(
    json.dumps({"before": truoc, "after": sau}, ensure_ascii=False))

# 4) Bản xem trước HTML của 3 sheet (đọc lại từ file Excel, không phải ảnh chụp)
e = html.escape
khoi = ""
for ten, bang in wb.items():
    cot = list(bang.columns)
    dau = "".join(f"<th>{e(str(c))}</th>" for c in cot)
    than = "".join(f"<tr><td>{e(str(r.iloc[0]))}</td>"
                   f"<td>{so_vn(int(r.iloc[1]))}</td></tr>"
                   for _, r in bang.iterrows())
    khoi += f"<div><h2>Sheet “{e(ten)}”</h2><table><tr>{dau}</tr>{than}</table></div>"
trang = f"""<!doctype html><html lang="vi"><meta charset="utf-8"><style>
body{{margin:0;width:1600px;height:560px;overflow:hidden;background:#fff;
font-family:Arial,Helvetica,sans-serif;color:#1d2b26}}
h1{{font-size:32px;margin:22px 32px 4px}} p{{font-size:21px;margin:0 32px 18px;
color:#55655f}} .luoi{{display:flex;gap:28px;margin:0 32px}} .luoi div{{flex:1}}
h2{{font-size:25px;margin:0 0 8px}} table{{border-collapse:collapse;width:100%}}
th{{background:#1F6F54;color:#fff;font-size:21px;padding:8px}}
td{{font-size:25px;padding:8px 12px;border-bottom:1px solid #d9e2dd}}
td:nth-child(2){{text-align:right}} tr:nth-child(even) td{{background:#f4f8f6}}
</style><h1>Bảng kết quả: file {e(FILE)}</h1>
<p>Đọc lại từ file Excel do bộ công cụ tạo · dữ liệu giả lập · đơn vị: đồng</p>
<div class="luoi">{khoi}</div>"""
Path("bao_cao_xem.html").write_text(trang, encoding="utf-8")
print("Đã xuất: ket_qua.csv, doanh_thu_chi_nhanh.json, cay_thu_muc.json,")
print("  bao_cao_xem.html")
