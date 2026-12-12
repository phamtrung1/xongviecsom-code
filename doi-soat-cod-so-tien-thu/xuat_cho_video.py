"""Xuất dữ liệu thật từ doi_soat_cod.xlsx cho hình ảnh trong video:
bảng CSV, số liệu cho biểu đồ cột, cây thư mục và một trang HTML xem trước."""
import csv
import html
import json
from pathlib import Path

import pandas as pd

from bao_cao_excel import VIEC_CAN_LAM


def tien(so):
    return "" if pd.isna(so) else f"{int(so):,}".replace(",", ".")


sheet = pd.read_excel("doi_soat_cod.xlsx", sheet_name=None)
chi_tiet, can = sheet["Chi tiết"], sheet["Cần xử lý"]
tong = sheet["Tổng hợp"]
dem = tong.iloc[:tong["Kết quả"].isna().idxmax()]
tien_df = pd.read_excel("doi_soat_cod.xlsx", sheet_name="Tổng hợp",
                        skiprows=len(dem) + 2)

# 1) Biểu đồ cột: số dòng theo kết quả
cot = [{"label": k, "value": int(v)} for k, v in zip(dem["Kết quả"],
                                                     dem["Số dòng"])]
Path("so_dong_theo_nhom.json").write_text(json.dumps(cot, ensure_ascii=False))

# 2) Bảng tiền cần đòi hoặc hỏi lại
with open("tien_can_doi.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Khoản", "Số tiền (đồng)"])
    for k, v in zip(tien_df["Khoản"], tien_df["Số tiền (đồng)"]):
        w.writerow([k, tien(v)])

# 3) Mỗi nhóm cần xử lý một dòng ví dụ (dòng có tiền thu hộ lớn nhất)
thu_tu = {k: i for i, k in enumerate(can["Kết quả"].unique())}
vi_du = (can.sort_values("Tiền thu hộ", ascending=False, kind="stable")
         .drop_duplicates("Kết quả")
         .sort_values("Kết quả", key=lambda c: c.map(thu_tu)))
with open("can_xu_ly.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Mã", "Kết quả", "Tiền COD", "Thu hộ"])
    for _, d in vi_du.iterrows():
        w.writerow([d["Mã chuẩn"], d["Kết quả"], tien(d["Tiền COD"]),
                    tien(d["Tiền thu hộ"])])

# 4) Cây thư mục trước / sau khi chạy (liệt kê file thật)
truoc = ["don_hang.xlsx", "doi_soat_dvvc_a.csv", "chuan_hoa.py",
         "doi_soat.py", "bao_cao_excel.py"]
moi = ["doi_soat_cod.xlsx", "├── Tổng hợp", "├── Cần xử lý",
       "└── Chi tiết"]
Path("cay_thu_muc.json").write_text(json.dumps(
    {"before": truoc, "after": truoc + moi}, ensure_ascii=False))

# 5) Trang HTML xem trước báo cáo (dựng từ chính file Excel vừa ghi)
e = html.escape
hang_dem = "".join(f"<tr><td>{e(k)}</td><td class=s>{v}</td></tr>"
                   for k, v in zip(dem["Kết quả"], dem["Số dòng"]))
hang_tien = "".join(
    f"<tr{' class=dam' if k.startswith('Cộng') else ''}><td>{e(k)}</td>"
    f"<td class=s>{tien(v)}</td></tr>"
    for k, v in zip(tien_df["Khoản"], tien_df["Số tiền (đồng)"]))
mau = {"Thu thiếu": "#F8CBAD", "Trùng dòng": "#F8CBAD",
       "Chưa có trong bảng kê": "#FFE699", "Mã lạ": "#FFE699",
       "Hoàn hàng": "#D9D9D9"}
hang_can = "".join(
    f"<tr style='background:{mau.get(d['Kết quả'], '#fff')}'>"
    f"<td>{e(str(d['Mã chuẩn']))}</td><td>{e(d['Kết quả'])}</td>"
    f"<td class=s>{tien(d['Tiền COD'])}</td>"
    f"<td class=s>{tien(d['Tiền thu hộ'])}</td>"
    f"<td>{e(VIEC_CAN_LAM[d['Kết quả']])}</td></tr>"
    for _, d in vi_du.iterrows())
trang = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<style>
body{{margin:0;background:#EEF1F5;font-family:-apple-system,Helvetica,
 Arial,sans-serif;color:#1B1F24}}
.khung{{width:1180px;margin:30px auto;background:#fff;padding:30px 40px;
 border-radius:14px;box-shadow:0 4px 18px #0002}}
h1{{font-size:34px;margin:0 0 4px}} .phu{{color:#666;font-size:19px}}
.hai{{display:flex;gap:36px;margin-top:22px}} .hai>div{{flex:1}}
h2{{font-size:22px;margin:18px 0 8px}}
table{{border-collapse:collapse;width:100%;font-size:19px}}
td,th{{border:1px solid #CCD2DA;padding:7px 10px;text-align:left}}
th{{background:#2F4A6D;color:#fff}} .s{{text-align:right}}
.dam td{{font-weight:700;background:#E2EFDA}}
</style></head><body><div class="khung">
<h1>Bảng kết quả đối soát COD</h1>
<div class="phu">Đơn vị vận chuyển A (giả định) · đơn gửi 01/11 đến 15/11/2026
 · dữ liệu tổng hợp · dựng lại từ doi_soat_cod.xlsx</div>
<div class="hai"><div><h2>Số dòng theo kết quả</h2><table>
<tr><th>Kết quả</th><th class=s>Số dòng</th></tr>{hang_dem}</table></div>
<div><h2>Tiền (đồng)</h2><table>
<tr><th>Khoản</th><th class=s>Số tiền</th></tr>{hang_tien}</table></div>
</div>
<h2>Cần xử lý (mỗi nhóm một ví dụ)</h2><table>
<tr><th>Mã</th><th>Kết quả</th><th class=s>Tiền COD</th>
<th class=s>Thu hộ</th><th>Việc cần làm</th></tr>{hang_can}</table>
</div></body></html>"""
Path("bao_cao.html").write_text(trang, encoding="utf-8")
print(f"so_dong_theo_nhom.json: {len(cot)} nhóm")
print(f"tien_can_doi.csv: {len(tien_df)} khoản, can_xu_ly.csv: {len(vi_du)} dòng")
print("bao_cao.html: trang xem trước dựng từ doi_soat_cod.xlsx")
