"""Xuất dữ liệu thật cho hình ảnh trong video: bảng, biểu đồ, cây thư mục và
bản xem trước HTML của trang 1 (cùng số liệu, cùng ảnh biểu đồ với file PDF)."""
import base64
import csv
import html
import json
from pathlib import Path

from cau_hinh import GHI_CHU, KHACH_HANG, KY, NGAY_LAP
from so_lieu import doc_du_lieu, pt, so, tinh_so_lieu

df, trung, sai_ngay = doc_du_lieu()
kpi, theo_tinh, theo_ngay, tre, hoan = tinh_so_lieu(df)


def ghi_csv(ten, tieu_de, dong):
    with open(ten, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([tieu_de, *dong])


# 1) Bảng kết quả theo tỉnh, xếp theo tỷ lệ đúng hạn tăng dần
xep = theo_tinh.sort_values("dung_han")
ghi_csv("bang_theo_tinh.csv", ["Tỉnh, thành", "Số đơn", "Hoàn", "Đúng hạn"],
        [[r.Index, so(r.don), r.hoan, pt(r.dung_han)] for r in xep.itertuples()])
# 2) Tỷ lệ đúng hạn theo tỉnh cho biểu đồ cột trong video
Path("dung_han_tinh.json").write_text(json.dumps(
    [{"label": t, "value": round(v, 1)} for t, v in xep["dung_han"].items()],
    ensure_ascii=False))
# 3) Cây thư mục trước / sau khi chạy (liệt kê file thật)
sau = sorted(f.name for f in Path("bao_cao").iterdir())
Path("cay_thu_muc.json").write_text(json.dumps({
    "before": ["du_lieu/", "└── van_don_T11_2026.xlsx", "fonts/", "cau_hinh.py",
               "so_lieu.py", "bieu_do.py", "mau_bao_cao.py", "xuat_pdf.py"],
    "after": ["bao_cao/"] + [f"├── {n}" for n in sau[:-1]] + [f"└── {sau[-1]}"]},
    ensure_ascii=False))


# 4) Bản xem trước HTML trang 1, nhúng đúng phông và ảnh biểu đồ của PDF
def nhung(file, loai):
    return f"data:{loai};base64," + base64.b64encode(
        Path(file).read_bytes()).decode()


e = html.escape
thap = theo_tinh["dung_han"].idxmin()
o = [(so(kpi["tong"]), "vận đơn trong kỳ"), (pt(kpi["thanh_cong"]),
     "giao thành công"), (pt(kpi["dung_han"]), "giao đúng hạn"),
     (so(kpi["cuoc"]), "tổng cước (đồng)")]
y = [f"Đã giao {so(kpi['giao'])} đơn, hoàn {kpi['hoan']} đơn, còn "
     f"{kpi['dang_giao']} đơn đang giao (chưa tính vào tỷ lệ).",
     f"Ngày {theo_ngay['don'].idxmax()}/11 nhiều đơn nhất: "
     f"{theo_ngay['don'].max()} đơn (đợt khuyến mãi 11/11).",
     f"Tỷ lệ đúng hạn thấp nhất ở {thap}: "
     f"{pt(theo_tinh.loc[thap, 'dung_han'])}."]
css = f"""@font-face{{font-family:B;font-weight:400;src:url({nhung(
"fonts/BeVietnamPro-Regular.ttf", "font/ttf")})}}
@font-face{{font-family:B;font-weight:700;src:url({nhung(
"fonts/BeVietnamPro-Bold.ttf", "font/ttf")})}}
body{{margin:0;background:#DDE3EA;font-family:B,sans-serif;color:#161616}}
.trang{{width:1000px;height:1414px;margin:28px auto;background:#fff;
 box-sizing:border-box;padding:70px 84px;box-shadow:0 6px 30px #0003}}
h1{{font-size:40px;margin:0}} .gui{{font-size:22px;margin:8px 0 30px}}
h2{{color:#1F4E79;font-size:32px;margin:0 0 14px}}
.o{{display:flex;gap:10px}} .o div{{flex:1;background:#EEF3F8;
 text-align:center;padding:18px 0}}
.o b{{display:block;font-size:31px}} .o span{{font-size:19px}}
ul{{font-size:22px;line-height:1.6;padding-left:26px}}
img{{width:100%}}"""
trang = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<style>{css}</style></head><body><div class="trang">
<h1>BÁO CÁO GIAO HÀNG {e(KY.upper())}</h1>
<div class="gui">Gửi: {e(KHACH_HANG)} · Ngày lập: {NGAY_LAP}</div>
<h2>1. Tổng quan</h2><div class="o">{"".join(
    f"<div><b>{a}</b><span>{b}</span></div>" for a, b in o)}</div>
<ul>{"".join(f"<li>{e(d)}</li>" for d in y)}</ul>
<img src="{nhung("bao_cao/bd_tinh.png", "image/png")}">
</div></body></html>"""
Path("xem_truoc_trang1.html").write_text(trang, encoding="utf-8")
Path("bieu_do_ngay.html").write_text(
    f'<!doctype html><body style="margin:0;background:#fff">'
    f'<img style="width:100%" src="{nhung("bao_cao/bd_ngay.png", "image/png")}">'
    "</body>", encoding="utf-8")
print(f"bang_theo_tinh.csv: {len(xep)} tỉnh")
print(f"dung_han_tinh.json: {len(xep)} cột · cay_thu_muc.json: {len(sau)} file")
print(f"xem_truoc_trang1.html, bieu_do_ngay.html · {GHI_CHU}")
