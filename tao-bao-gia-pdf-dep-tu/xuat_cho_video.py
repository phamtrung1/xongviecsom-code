"""Xuất dữ liệu thật cho hình ảnh trong video: bảng kết quả, biểu đồ, cây
thư mục và bản xem trước HTML của một báo giá (cùng nội dung với file PDF)."""
import base64
import csv
import html
import json
from pathlib import Path

from openpyxl import load_workbook

from cau_hinh import COT_YEU_CAU, MAU_CHINH, MAU_NHAT, SHOP
from doc_du_lieu import dinh_dang, doc_bang, doc_bang_gia, gom_bao_gia
from mau_bao_gia import COT, dong_tong, ghi_chu

XEM_TRUOC = "BG-001"


def ghi_csv(ten, tieu_de, cac_dong):
    with open(ten, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(tieu_de)
        w.writerows(cac_dong)


# 1) Vài dòng thô của hai file Excel (giá trị thật trong ô)
ws = load_workbook("bang_gia.xlsx").worksheets[0]
tho = list(ws.iter_rows(values_only=True))
chon = tho[1:5] + [d for d in tho if d[0] in ("AM-03", "LO-04")]
ghi_csv("bang_gia_xem.csv", tho[0],
        [[*d[:3], repr(d[3]) if isinstance(d[3], str) else dinh_dang(d[3]),
          d[4]] for d in chon])
ws = load_workbook("yeu_cau_bao_gia.xlsx").worksheets[0]
tho = list(ws.iter_rows(values_only=True))
ghi_csv("yeu_cau_xem.csv", tho[0],
        [[d[0], f"{d[1]:%d/%m/%Y}", d[2], d[3], repr(d[4]), d[5]]
         for d in tho[1:7]])

# 2) Sổ theo dõi: mỗi yêu cầu báo giá một dòng
bang_gia, _ = doc_bang_gia("bang_gia.xlsx")
hop_le, giu_lai, _ = gom_bao_gia(doc_bang("yeu_cau_bao_gia.xlsx",
                                          COT_YEU_CAU), bang_gia)
ws = load_workbook("so_bao_gia.xlsx")["Sổ báo giá"]
so = [d for d in ws.iter_rows(min_row=2, values_only=True)]
ghi_csv("so_bao_gia.csv",
        ["Báo giá", "Khách hàng", "Món", "Trang", "Chiết khấu", "Tổng cộng"],
        [[d[0], d[2], d[3], d[4], dinh_dang(d[6]), dinh_dang(d[8])]
         for d in so if d[8] is not None]
        + [[d[0], "(giữ lại)", "", "", "", d[9].replace("Giữ lại: ", "")]
           for d in so if d[8] is None])

# 3) Biểu đồ: tổng giá trị từng báo giá
json.dump([{"label": f"{bg['so']} · {bg['khach']}", "value": bg["tong"]}
           for bg in sorted(hop_le, key=lambda b: -b["tong"])],
          open("gia_tri_bao_gia.json", "w", encoding="utf-8"),
          ensure_ascii=False)

# 4) Cây thư mục trước / sau khi chạy (liệt kê file thật)
pdfs = [f.name for f in sorted(Path("bao_gia_pdf").glob("*.pdf"))]
truoc = ["bang_gia.xlsx", "yeu_cau_bao_gia.xlsx", "cau_hinh.py",
         "doc_du_lieu.py", "mau_bao_gia.py", "tao_bao_gia.py", "fonts/",
         "├── BeVietnamPro-Regular.ttf", "├── BeVietnamPro-Bold.ttf",
         "└── OFL.txt"]
sau = ["so_bao_gia.xlsx", "bao_gia_pdf/"]
sau += [f"├── {n}" for n in pdfs[:-1]] + [f"└── {pdfs[-1]}"]
Path("cay_thu_muc.json").write_text(
    json.dumps({"before": truoc, "after": sau}, ensure_ascii=False))


# 5) Bản xem trước HTML của một báo giá, nhúng đúng phông dùng trong PDF
def phong(ten, dam):
    b64 = base64.b64encode(Path(f"fonts/{ten}").read_bytes()).decode()
    return (f"@font-face{{font-family:BVP;font-weight:{dam};"
            f"src:url(data:font/ttf;base64,{b64})}}")


bg = next(b for b in hop_le if b["so"] == XEM_TRUOC)
e = html.escape
rgb = "rgb({},{},{})".format
can = {"L": "left", "C": "center", "R": "right"}
dau_bang = "".join(f"<th style='width:{w / 1.8}%;text-align:{can[a]}'>"
                   f"{e(t)}</th>" for t, w, a in COT)
than_bang = "".join(
    "<tr>" + "".join(f"<td style='text-align:{can[a]}'>{e(str(v))}</td>"
                     for v, (_, _, a) in zip(
                         (i, d["ma"], d["ten"], d["dvt"], d["sl"],
                          dinh_dang(d["gia"]), dinh_dang(d["thanh_tien"])),
                         COT)) + "</tr>"
    for i, d in enumerate(bg["dong"], 1))
tong = "".join(f"<div><span>{e(n)}</span><span>{e(v)}</span></div>"
               for n, v in dong_tong(bg))
chu_thich = "".join(f"<li>{e(g)}</li>" for g in ghi_chu(bg))
css = (phong("BeVietnamPro-Regular.ttf", 400)
       + phong("BeVietnamPro-Bold.ttf", 700) + f"""
html,body{{margin:0;background:#DDE3E7}}
body{{font-family:BVP,sans-serif;color:#1A1A1A}}
.trang{{width:1060px;margin:36px auto;background:#fff;padding-bottom:30px}}
.dai{{background:{rgb(*MAU_CHINH)};color:#fff;padding:26px 64px;
 display:flex;justify-content:space-between}}
.dai b{{font-size:40px}} .dai small{{display:block;font-size:19px}}
.tt{{display:grid;grid-template-columns:110px 470px 160px 1fr;
 font-size:22px;row-gap:8px;padding:30px 64px 12px}}
.tt b{{font-weight:700}}
table{{border-collapse:collapse;margin:10px 64px;width:932px;font-size:20px}}
th{{background:{rgb(*MAU_CHINH)};color:#fff;padding:9px 8px}}
td{{padding:8px;border-bottom:1px solid #CDD7DA}}
tr:nth-child(even) td{{background:{rgb(*MAU_NHAT)}}}
.tong{{width:420px;margin:22px 64px 0 auto;font-size:22px}}
.tong div{{display:flex;justify-content:space-between;padding:5px 0}}
.tong .chot{{background:{rgb(*MAU_CHINH)};color:#fff;font-weight:700;
 font-size:26px;padding:12px 10px;margin-top:6px}}
.ghi{{padding:22px 64px 0;font-size:18px}}
.ghi ul{{margin:6px 0;padding-left:22px}}""")
trang = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<style>{css}</style></head><body><div class="trang">
<div class="dai"><div><b>{e(SHOP['ten'])}</b><small>{e(SHOP['mo_ta'])}</small>
</div><div style="text-align:right"><b>BÁO GIÁ</b><small>Số: {e(bg['so'])}
</small></div></div>
<div class="tt"><b>Kính gửi:</b><span>{e(bg['khach'])}</span><b>Ngày lập:</b>
<span>{bg['ngay']:%d/%m/%Y}</span><b>Nơi giao:</b><span>{e(bg['noi_giao'])}
</span><b>Hiệu lực đến:</b><span>{bg['han']:%d/%m/%Y}</span></div>
<table><tr>{dau_bang}</tr>{than_bang}</table>
<div class="tong">{tong}<div class="chot"><span>TỔNG CỘNG</span>
<span>{dinh_dang(bg['tong'])} đ</span></div></div>
<div class="ghi"><b>Ghi chú</b><ul>{chu_thich}</ul></div>
</div></body></html>"""
Path("xem_truoc_bao_gia.html").write_text(trang, encoding="utf-8")

print("Đã xuất: bang_gia_xem.csv, yeu_cau_xem.csv, so_bao_gia.csv,")
print(f"  gia_tri_bao_gia.json ({len(hop_le)} cột), cay_thu_muc.json "
      f"({len(pdfs)} PDF)")
print(f"xem_truoc_bao_gia.html: {bg['so']} · {bg['khach']} · "
      f"{len(bg['dong'])} món · {dinh_dang(bg['tong'])} đồng")
