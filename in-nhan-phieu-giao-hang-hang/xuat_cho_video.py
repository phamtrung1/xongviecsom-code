"""Xuất dữ liệu thật cho hình ảnh trong video: bản xem trước HTML của hai
nhãn (vẽ bằng CHÍNH hàm ve_nhan), biểu đồ cỡ chữ, cây thư mục."""
import base64
import csv
import html
import json
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

from mau_nhan import H, W, ve_nhan

S = 5.2                                  # 1 mm = 5,2 px trên ảnh xem trước


class VeHTML:
    """Nhận đúng các lệnh vẽ mà ve_nhan gọi, nhưng ghi ra HTML."""

    def __init__(self):
        self.x = self.y = 0
        self.co, self.dam, self.phan = 10, False, []

    def set_line_width(self, _):
        pass

    def set_xy(self, x, y):
        self.x, self.y = x, y

    def set_font(self, _ten, kieu, co):
        self.dam, self.co = kieu == "B", co

    def _chu(self, w, h, noi_dung, align, xuong_dong):
        can = {"C": "center", "R": "right"}.get(align, "left")
        st = (f"left:{self.x * S:.1f}px;top:{self.y * S:.1f}px;"
              f"width:{w * S:.1f}px;line-height:{h * S:.1f}px;"
              f"font-size:{self.co * 0.3528 * S:.1f}px;text-align:{can};"
              f"font-weight:{700 if self.dam else 400};padding:0 {S}px;"
              f"white-space:{'normal' if xuong_dong else 'nowrap'}")
        self.phan.append(f'<div style="{st}">{html.escape(noi_dung)}</div>')

    def cell(self, w, h, noi_dung, align="L"):
        self._chu(w, h, noi_dung, align, False)

    def multi_cell(self, w, h, noi_dung, align="L"):
        self._chu(w, h, noi_dung, align, True)

    def rect(self, x, y, w, h):
        self.phan.append(f'<i style="left:{x * S:.1f}px;top:{y * S:.1f}px;'
                         f'width:{w * S:.1f}px;height:{h * S:.1f}px"></i>')

    def line(self, x1, y1, x2, _y2):
        self.phan.append(f'<i style="left:{x1 * S:.1f}px;top:{y1 * S:.1f}px;'
                         f'width:{(x2 - x1) * S:.1f}px;height:0"></i>')


def phong(ten, dam):
    b64 = base64.b64encode(Path(f"fonts/{ten}").read_bytes()).decode()
    return (f"@font-face{{font-family:BVP;font-weight:{dam};"
            f"src:url(data:font/ttf;base64,{b64})}}")


don = json.loads(Path("don_da_in.json").read_text(encoding="utf-8"))
# Nhãn thứ hai: chữ địa chỉ nhỏ nhất, ưu tiên đơn đã chuyển khoản, nhiều món
nho_nhat = min(range(len(don)), key=lambda i: (
    don[i]["co_chu"], don[i]["thu_ho"] > 0, -len(don[i]["hang"]), i))
o_nhan = []
for i in (0, nho_nhat):
    ve = VeHTML()
    ve_nhan(ve, don[i], 0, 0, i + 1, len(don))
    tieu_de = f"Nhãn {i + 1}/{len(don)} · địa chỉ cỡ chữ {don[i]['co_chu']}"
    o_nhan.append(f'<figure><figcaption>{tieu_de}</figcaption>'
                  f'<div class="nhan">{"".join(ve.phan)}</div></figure>')
css = phong("BeVietnamPro-Regular.ttf", 400) + phong(
    "BeVietnamPro-Bold.ttf", 700) + f"""
html,body{{margin:0;background:#DDE3EA;font-family:BVP,sans-serif}}
main{{display:flex;justify-content:center;gap:60px;padding-top:18px}}
figure{{margin:0}} figcaption{{font-size:24px;font-weight:700;
color:#23324a;text-align:center;margin-bottom:10px}}
.nhan{{position:relative;width:{W * S}px;height:{H * S}px;background:#fff;
box-shadow:0 6px 24px rgba(0,0,0,.18);color:#111}}
.nhan div,.nhan i{{position:absolute;box-sizing:border-box}}
.nhan i{{border:2px solid #111}}"""
Path("xem_truoc_nhan.html").write_text(
    f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>{css}'
    f'</style></head><body><main>{"".join(o_nhan)}</main></body></html>',
    encoding="utf-8")

# Vài dòng thô của file sáng, đọc thẳng bằng openpyxl (giữ nguyên kiểu ô)
ws = load_workbook("don_hang/don_sang.xlsx").active
tieu_de, *dong = ws.iter_rows(values_only=True)
lay = {"MA1201", "MA1203", "MA1206", "MA1213"}
da_lay, chon = set(), []
for r in dong:
    if r[0] in lay and r[0] not in da_lay:
        da_lay.add(r[0])
        kieu = "số" if isinstance(r[3], int) else "chữ"
        chon.append([r[0], r[2], f"{r[3]}  (ô kiểu {kieu})", r[5], r[8]])
with open("dong_tho.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows([["Mã đơn", "Người nhận", "Số điện thoại",
                              "Sản phẩm", "Thanh toán"], *chon])

co = Counter(d["co_chu"] for d in don)
Path("co_chu.json").write_text(json.dumps(
    [{"label": f"Cỡ {k}", "value": co[k]} for k in sorted(co, reverse=True)],
    ensure_ascii=False), encoding="utf-8")

truoc = ["cau_hinh.py", "gop_don.py", "mau_nhan.py", "in_nhan.py",
         "fonts/  (Be Vietnam Pro + OFL.txt)", "don_hang/"]
truoc += [f"├── {f.name}" for f in sorted(Path("don_hang").glob("*.xlsx"))]
sau = [f"{f}  ({Path(f).stat().st_size // 1024} KB)" for f in
       ("nhan_A6.pdf", "nhan_4_tren_A4.pdf")]
sau += ["doi_chieu.csv  (bảng đối chiếu từng nhãn)",
        "can_xem.csv    (đơn bị giữ lại)"]
Path("cay_thu_muc.json").write_text(json.dumps(
    {"before": truoc, "after": sau}, ensure_ascii=False), encoding="utf-8")
print(f"xem_truoc_nhan.html: nhãn 1 và nhãn {nho_nhat + 1} "
      f"(cỡ chữ địa chỉ nhỏ nhất)")
print("co_chu.json: " + ", ".join(f"cỡ {k}: {co[k]} nhãn"
                                  for k in sorted(co, reverse=True)))
print(f"dong_tho.csv: {len(chon)} dòng thô của file sáng")
