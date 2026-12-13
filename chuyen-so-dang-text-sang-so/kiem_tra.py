"""Đọc lại file kết quả: còn ô chữ nào không, đúng với đáp án không; xuất hình."""
import html
import json
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

from cach_nhanh import CACH, vn
from chuyen_ca_file import COT_SO, KET_QUA, THU_MUC, doc_file
from chuyen_so import doc_so, quyet_dinh


def dem_kieu_o(ws):
    """Đếm ô số và ô chữ trong các cột số của một sheet."""
    so = chu = 0
    tieu_de = [o.value for o in ws[1]]
    for j, c in enumerate(tieu_de, start=1):
        if c in COT_SO:
            for (o,) in ws.iter_rows(min_row=2, min_col=j, max_col=j):
                if isinstance(o.value, (int, float)):
                    so += 1
                elif o.value is not None:
                    chu += 1
    return so, chu


dap_an = json.loads(Path("dap_an.json").read_text())
truoc = load_workbook(THU_MUC / "ban_hang_T11_2026.xlsx")
so_t, chu_t = dem_kieu_o(truoc.active)
kho = doc_file(THU_MUC / "nhap_kho_T11_2026.csv")
chu_t += kho.size - 3 * len(kho)                 # CSV: 4 cột số, đều là chữ
wb = load_workbook(KET_QUA)
print(f"Đọc lại {KET_QUA.name}: các sheet {', '.join(wb.sheetnames)}")
chu_s = 0
dung = sai = cho = 0
for sheet, khoa in [("Bán hàng", "ban_hang"), ("Nhập kho", "nhap_kho")]:
    so, chu = dem_kieu_o(wb[sheet])
    chu_s += chu
    print(f"  {sheet:<9}: {so:>5} ô số, {chu} ô chữ")
    df = pd.read_excel(KET_QUA, sheet_name=sheet, dtype=object)
    for c in [c for c in COT_SO if c in df.columns]:
        for i, v in df[c].items():
            if isinstance(v, str):
                cho += 1
            elif abs(v - dap_an[khoa][i][c]) < 1e-6:
                dung += 1
            else:
                sai += 1
print(f"Ô số đang lưu dạng chữ: trước {vn(chu_t)} → sau {chu_s}")
print(f"Chấm với đáp án: {vn(dung)} ô đúng, {sai} ô sai, {cho} ô chờ kiểm tra")

ban = pd.read_excel(KET_QUA, sheet_name="Bán hàng", dtype=object)
tong_script = sum(v for v in ban["Thành tiền"] if not isinstance(v, str))
tong_dung = sum(r["Thành tiền"] for r in dap_an["ban_hang"])
hong = sum(r["Thành tiền"] for r in dap_an["ban_hang"] if r["hong"]
           and "Thành tiền" in r["hong"])
print(f"Tổng Thành tiền Bán hàng: {vn(tong_script)} đ")
print(f"  Đáp án {vn(tong_dung)} đ, chênh {vn(tong_dung - tong_script)} đ")
print("  Phần chênh " + ("đúng bằng 2 ô hỏng đang chờ kiểm tra"
                         if tong_dung - tong_script == hong else "KHÔNG KHỚP"))

# ---------- Hình cho video: số ô đọc đúng của từng cách
nhanh = json.loads(Path("cach_nhanh.json").read_text())
cot = [{"label": k, "value": nhanh["diem"][k]["Đúng"]} for k in CACH]
cot += [{"label": "Script", "value": dung}]
Path("o_doc_dung.json").write_text(json.dumps(cot, ensure_ascii=False))

# ---------- Bảng trước/sau: cùng giá trị gốc, các cách đọc khác nhau
ban_goc = doc_file(THU_MUC / "ban_hang_T11_2026.xlsx")
kho_goc = doc_file(THU_MUC / "nhap_kho_T11_2026.csv")
quy_uoc_kho = quyet_dinh(kho_goc["Thành tiền"])[0]
mau = [("1.250.000 đ", "vn"), ("125.500", "vn"), ("(350.000)", "vn"),
       ("12,5", "vn"), ("1 250 000", "vn"), ("31,887,750.00", "us"),
       ("25,000", quy_uoc_kho)]


def dep(v):
    if v is None:
        return "(trống)"
    return f"{v:,.2f}".rstrip("0").rstrip(".").replace(",", "_").replace(
        ".", ",").replace("_", ".")


dong = []
for goc, qu in mau:
    so = doc_so(goc, qu)[0]
    dung_v = float(so) if so is not None else None
    hang = [goc] + [dep(h(goc)) for h in CACH.values()] + [dep(dung_v)]
    dong.append((hang, [h(goc) for h in CACH.values()], dung_v))

o_html = []
for hang, cac_kq, dung_v in dong:
    tds = [f"<td class='goc'>{html.escape(hang[0])}</td>"]
    for chu, v in zip(hang[1:-1], cac_kq):
        lop = "ok" if v is not None and abs(v - dung_v) < 1e-6 else "sai"
        tds.append(f"<td class='{lop}'>{html.escape(chu)}</td>")
    tds.append(f"<td class='ok dam'>{html.escape(hang[-1])}</td>")
    o_html.append("<tr>" + "".join(tds) + "</tr>")
dau = ["Ô gốc (chữ)"] + list(CACH) + ["Script"]
trang = f"""<!doctype html><html lang="vi"><meta charset="utf-8"><style>
body{{margin:0;width:1600px;height:560px;overflow:hidden;background:#fff;
font-family:Arial,Helvetica,sans-serif;color:#1d2b26}}
h1{{font-size:32px;margin:20px 28px 4px}} p{{font-size:21px;margin:0 28px 14px;
color:#55655f}} table{{border-collapse:collapse;margin:0 28px;width:1544px}}
th{{background:#1F6F54;color:#fff;font-size:22px;padding:8px}}
td{{font-size:26px;padding:9px 12px;border-bottom:1px solid #d9e2dd;
text-align:right;white-space:nowrap}} td.goc{{text-align:left;
font-family:Menlo,monospace;background:#f4f8f6}}
td.sai{{background:#F8CBAD}} td.dam{{font-weight:bold}}
</style><h1>Bảng kết quả: cùng một ô chữ, năm cách đọc</h1>
<p>Kết quả chạy thật · ô cam: sai hoặc bỏ trống · dữ liệu giả lập</p>
<table><tr>{"".join(f"<th>{html.escape(d)}</th>" for d in dau)}</tr>
{"".join(o_html)}</table>"""
Path("truoc_sau.html").write_text(trang, encoding="utf-8")

pd.read_excel(KET_QUA, sheet_name="Cần kiểm tra").to_csv(
    "can_kiem_tra.csv", index=False)
Path("cay_thu_muc.json").write_text(json.dumps({
    "before": ["du_lieu/", "├── ban_hang_T11_2026.xlsx",
               "└── nhap_kho_T11_2026.csv", "chuyen_so.py", "chuyen_ca_file.py"],
    "after": ["du_lieu/  (giữ nguyên, không sửa)", "ket_qua/",
              "└── so_lieu_da_chuyen.xlsx", "    ├── Bán hàng",
              "    ├── Nhập kho", "    └── Cần kiểm tra"]}, ensure_ascii=False))
print("Đã xuất: truoc_sau.html, o_doc_dung.json, can_kiem_tra.csv")
