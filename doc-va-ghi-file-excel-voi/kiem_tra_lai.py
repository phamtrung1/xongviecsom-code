"""Đọc lại file báo cáo vừa ghi để kiểm tra chéo, rồi xuất dữ liệu thật cho
hình minh họa trong video (CSV, JSON, HTML)."""
import html
import json
from pathlib import Path

import openpyxl
import pandas as pd

from doc_quy import doc_quy


def so_vn(n):
    return f"{n:,.0f}".replace(",", ".")


bc = pd.read_excel("bao_cao_Q3.xlsx", sheet_name=None)
print(f"Đọc lại bao_cao_Q3.xlsx: {len(bc)} sheet")
for ten, bang in bc.items():
    print(f"  {ten:<16}{len(bang):>4} dòng x {len(bang.columns)} cột")

goc = doc_quy("du_lieu/xuat_kho_Q3_2026.xlsx")["Thành tiền"].sum()
tong = {"Theo phòng ban": bc["Theo phòng ban"]["Thành tiền"].sum(),
        "Theo tháng": bc["Theo tháng"]["Thành tiền"].sum(),
        "Chi tiết": bc["Chi tiết"]["Thành tiền"].sum()}
khop = all(v == goc for v in tong.values())
print(f"Kiểm tra chéo, file gốc: {so_vn(goc)} đ")
for ten, v in tong.items():
    print(f"  tổng sheet {ten:<16}{so_vn(v):>13} đ")
print("  ->", "khớp" if khop else "LỆCH, cần kiểm tra")
ngay = bc["Chi tiết"]["Ngày"]
print(f"Cột Ngày trong sheet Chi tiết: {ngay.dtype}, từ"
      f" {ngay.min():%d/%m/%Y} đến {ngay.max():%d/%m/%Y}")

# Mã NV: trong file là ô gì? Đọc lại không khai báo dtype thì ra gì?
o = openpyxl.load_workbook("bao_cao_Q3.xlsx")["Chi tiết"]["D2"]
print(f"Ô D2 (Mã NV) trong file: {o.value!r}, kiểu ô '{o.data_type}'"
      " (s = chữ, n = số)")
print(f"  Đọc lại không dtype: {bc['Chi tiết']['Mã NV'].dtype},"
      f" ví dụ {bc['Chi tiết']['Mã NV'].iloc[0]}")
bc["Chi tiết"] = pd.read_excel("bao_cao_Q3.xlsx", sheet_name="Chi tiết",
                               dtype={"Mã NV": str})
print(f"  Đọc lại có dtype:    ví dụ '{bc['Chi tiết']['Mã NV'].iloc[0]}'")

# 1) Bảng theo phòng ban (CSV cho cảnh bảng) và biểu đồ (JSON, triệu đồng)
pb = bc["Theo phòng ban"]
pb.assign(**{"Thành tiền": pb["Thành tiền"].map(so_vn)}).to_csv(
    "bang_phong_ban.csv", index=False)
cot = [{"label": r["Phòng ban"], "value": round(r["Thành tiền"] / 1e6)}
       for _, r in pb.iterrows()]
Path("cot_phong_ban.json").write_text(json.dumps(cot, ensure_ascii=False))
print("Biểu đồ (triệu đồng):",
      " | ".join(f"{c['label']} {c['value']}" for c in cot[:3]))
print("                     ",
      " | ".join(f"{c['label']} {c['value']}" for c in cot[3:]))

# 2) Bảng top mặt hàng (CSV)
top = bc["Top mặt hàng"]
top.assign(**{"Thành tiền": top["Thành tiền"].map(so_vn)}).to_csv(
    "bang_top_hang.csv", index=False)
print("Sheet Theo phòng ban:")
for _, r in pb.iterrows():
    print(f"  {r['Phòng ban']:<12}{r['Số phiếu']:>4} phiếu"
          f"{so_vn(r['Thành tiền']):>14} đ")
print("Sheet Top mặt hàng:")
for _, r in top.iterrows():
    print(f"  {r['Mặt hàng']:<22}{so_vn(r['Thành tiền']):>14} đ")

# 3) Trang xem trước HTML: 4 sheet của file báo cáo, đọc lại từ file thật
def bang_html(df, n):
    dau = "".join(f"<th>{html.escape(str(c))}</th>" for c in df.columns)
    than = ""
    for _, r in df.head(n).iterrows():
        o = []
        for c in df.columns:
            v = r[c]
            if c in ("Thành tiền", "Đơn giá") and pd.notna(v):
                v = so_vn(v)
            elif hasattr(v, "strftime"):
                v = v.strftime("%d/%m/%Y")
            o.append(f"<td>{'' if pd.isna(v) else html.escape(str(v))}</td>")
        than += "<tr>" + "".join(o) + "</tr>"
    return f"<table><tr>{dau}</tr>{than}</table>"


ct = bc["Chi tiết"][["Ngày", "Số phiếu", "Phòng ban", "Mã NV", "Mặt hàng",
                     "SL", "Đơn giá", "Thành tiền"]]
trang = f"""<!doctype html><html lang="vi"><meta charset="utf-8"><style>
body{{margin:0;width:1600px;height:720px;overflow:hidden;background:#F3F6F4;
font-family:Arial,Helvetica,sans-serif;color:#18261F}}
h1{{font-size:32px;margin:22px 32px 4px}} p{{font-size:20px;margin:0 32px 14px;
color:#56665E}} .hang{{display:flex;gap:20px;margin:0 32px 18px}}
.the{{background:#fff;border:1px solid #DCE5E0;border-radius:12px;
padding:12px 18px}} h2{{font-size:22px;margin:2px 0 8px}}
table{{border-collapse:collapse}} th{{background:#1F6F54;color:#fff;
font-size:18px;padding:6px 10px;text-align:left}} td{{font-size:20px;
padding:5px 10px;border-bottom:1px solid #E3EAE6;white-space:nowrap}}
</style><h1>Bảng kết quả: bao_cao_Q3.xlsx (đọc lại bằng pandas)</h1>
<p>Sổ xuất kho văn phòng phẩm quý 3/2026 · công ty giả định · dữ liệu giả lập
· tổng {so_vn(goc)} đồng</p>
<div class="hang"><div class="the"><h2>Sheet “Theo phòng ban”</h2>
{bang_html(pb, 5)}</div><div class="the"><h2>Sheet “Theo tháng”</h2>
{bang_html(bc["Theo tháng"], 3)}</div><div class="the">
<h2>Sheet “Top mặt hàng”</h2>{bang_html(top, 5)}</div></div>
<div class="hang"><div class="the"><h2>Sheet “Chi tiết” (4/{len(bc["Chi tiết"])}
dòng đầu)</h2>{bang_html(ct, 4)}</div></div>"""
Path("xem_truoc.html").write_text(trang, encoding="utf-8")

# 4) Cây thư mục trước / sau khi chạy
truoc = ["xuat-kho/", "├── du_lieu/", "│   └── xuat_kho_Q3_2026.xlsx",
         "│       4 sheet: Tháng 7, 8, 9, Ghi chú", "├── doc_quy.py",
         "└── ghi_bao_cao.py"]
sau = ["xuat-kho/", "├── du_lieu/          giữ nguyên, không sửa",
       "├── doc_quy.py", "├── ghi_bao_cao.py", "└── bao_cao_Q3.xlsx"]
for k, (ten, bang) in enumerate(bc.items()):
    nhanh = "└" if k == len(bc) - 1 else "├"
    sau.append(f"    {nhanh}── {ten:<15} {so_vn(len(bang))} dòng")
Path("cay_thu_muc.json").write_text(
    json.dumps({"before": truoc, "after": sau}, ensure_ascii=False, indent=1))
print("Đã xuất: bang_phong_ban.csv, bang_top_hang.csv, cot_phong_ban.json,")
print("         xem_truoc.html, cay_thu_muc.json")
