"""Xuất dữ liệu thật cho hình ảnh trong video: ảnh thẻ xem trước (HTML),
bảng chuẩn hóa và danh sách cần xem lại (CSV), cây thư mục (JSON)."""
import base64
import csv
import json
import unicodedata
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

import cau_hinh as ch
from chuan_hoa import chuan_hoa_ma, chuan_hoa_ten


def nhung(file):                       # nhúng PNG vào HTML
    return "data:image/png;base64," + base64.b64encode(
        Path(file).read_bytes()).decode()


# 1) Bảng chuẩn hóa: giá trị gốc trong Excel -> giá trị in trên thẻ
ws = load_workbook(ch.FILE_DANH_SACH)["Nhân viên"]
dong = []
for i, r in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
    for goc, moi in ((r[1], chuan_hoa_ma(r[1])), (r[2], chuan_hoa_ten(r[2]))):
        if goc != moi:
            ghi = " (Unicode tổ hợp)" if unicodedata.is_normalized(
                "NFD", goc) and goc != unicodedata.normalize("NFC", goc) else ""
            dong.append([i, f"“{goc}”{ghi}", moi])
with open("chuan_hoa.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows([["Dòng", "Trong Excel", "Sau chuẩn hóa"]] + dong)
print(f"chuan_hoa.csv: {len(dong)} ô được sửa")

# 2) Danh sách cần xem lại, đọc lại từ file báo cáo
xl = pd.read_excel("bao_cao_tao_the.xlsx", sheet_name="Cần xem lại",
                   dtype=str).fillna("")
xl.to_csv("can_xem_lai.csv", index=False)
print(f"can_xem_lai.csv: {len(xl)} mục")

# 3) Ba thẻ xem trước: thẻ đầu, thẻ tên dài, thẻ từng lỗi Unicode
chon = ["NV0001", "NV0007", "NV0016"]
anh = "".join(f'<figure><img src="{nhung(f"the_png/{m}.png")}">'
              f"<figcaption>{m}.png</figcaption></figure>" for m in chon)
Path("xem_truoc_the.html").write_text(f"""<!doctype html><html lang="vi">
<meta charset="utf-8"><style>
body{{margin:0;width:1600px;height:900px;background:#E7ECEA;display:flex;
justify-content:center;align-items:center;gap:44px;font-family:Arial}}
figure{{margin:0;text-align:center}} img{{height:770px;border-radius:14px;
box-shadow:0 6px 24px rgba(0,0,0,.25)}} figcaption{{font-size:24px;
margin-top:12px;color:#334}}</style>{anh}</html>""", encoding="utf-8")
print(f"xem_truoc_the.html: {', '.join(chon)} (PNG thật do script vẽ)")

# 4) Trang A4 đầu tiên dựng lại từ đúng file PNG và tọa độ như trong PDF
mm = 860 / 297
le_x = (210 - ch.COT_A4 * ch.RONG_MM - (ch.COT_A4 - 1) * ch.KHE_MM) / 2
le_y = (297 - ch.HANG_A4 * ch.CAO_MM - (ch.HANG_A4 - 1) * ch.KHE_MM) / 2
bc = pd.read_excel("bao_cao_tao_the.xlsx", sheet_name="Đã tạo thẻ", dtype=str)
da_tao = bc["Mã NV"].tolist()
nho = bc[bc["Cỡ chữ tên"].astype(int) < 44]
print("Thẻ tự thu nhỏ chữ họ tên: " + ", ".join(
    f"{r['Mã NV']} (cỡ {r['Cỡ chữ tên']})" for _, r in nho.iterrows()))
o_the = ""
for o, ma in enumerate(da_tao[:ch.COT_A4 * ch.HANG_A4]):
    x = (le_x + (o % ch.COT_A4) * (ch.RONG_MM + ch.KHE_MM)) * mm
    y = (le_y + (o // ch.COT_A4) * (ch.CAO_MM + ch.KHE_MM)) * mm
    o_the += (f'<img src="{nhung(f"the_png/{ma}.png")}" style="left:{x:.1f}px;'
              f'top:{y:.1f}px;width:{ch.RONG_MM * mm:.1f}px">')
Path("trang_a4.html").write_text(f"""<!doctype html><html lang="vi">
<meta charset="utf-8"><style>
body{{margin:0;width:1600px;height:900px;background:#E7ECEA;
font-family:Arial;display:flex;align-items:center;gap:60px}}
.a4{{position:relative;margin-left:120px;width:{210 * mm:.0f}px;
height:860px;background:#fff;box-shadow:0 6px 24px rgba(0,0,0,.25)}}
.a4 img{{position:absolute;outline:1px solid #999}}
p{{font-size:34px;color:#223;line-height:1.5;margin:0}}
</style><div class="a4">{o_the}</div><p>Trang 1 của the_nhan_vien_A4.pdf<br>
9 thẻ 54 x 85,6 mm trên khổ A4<br>khe {ch.KHE_MM} mm, viền xám để cắt</p>
</html>""", encoding="utf-8")
print("trang_a4.html: trang 1, 9 thẻ, cùng tọa độ với file PDF")

# 5) Cây thư mục trước / sau khi chạy (liệt kê file thật)
png = sorted(f.name for f in Path("the_png").glob("*.png"))
truoc = [ch.FILE_DANH_SACH, f"{ch.THU_MUC_ANH}/  ({len(list(Path(ch.THU_MUC_ANH).iterdir()))} ảnh)",
         "fonts/", "cau_hinh.py", "tao_the.py", "ve_the.py", "ma_qr.py"]
sau = ["the_nhan_vien_A4.pdf", "bao_cao_tao_the.xlsx", "the_png/"]
sau += [f"├── {n}" for n in png[:5]] + [f"│   … thêm {len(png) - 6} file",
                                        f"└── {png[-1]}"]
Path("cay_thu_muc.json").write_text(
    json.dumps({"before": truoc, "after": sau}, ensure_ascii=False))
print(f"cay_thu_muc.json: {len(png)} file PNG trong the_png/")
