"""Đọc lại file bảng kê vừa tạo để kiểm tra chéo, rồi xuất dữ liệu cho hình ảnh.

Mọi con số trên hình trong video đều lấy từ file bang_ke_dau_vao.xlsx thật.
"""
import csv
import json
from pathlib import Path

import pandas as pd

from hoa_don import so_vn

# dtype=str để giữ nguyên mã số thuế và số hóa đơn (không mất số 0 đầu)
bao_cao = pd.read_excel("bang_ke_dau_vao.xlsx", sheet_name=None,
                        dtype={"MST người bán": str, "Số HĐ": str, "MST": str})
print(f"Đọc lại bang_ke_dau_vao.xlsx: {len(bao_cao)} sheet")
for ten, b in bao_cao.items():
    print(f"  {ten}: {so_vn(len(b))} dòng x {len(b.columns)} cột")

bk = bao_cao["Bảng kê"]
ts = bao_cao["Theo thuế suất"]
ncc = bao_cao["Theo nhà cung cấp"]
xem = bao_cao["Cần kiểm tra"]

thue = {int(bk["Tiền thuế"].sum()), int(ts["Tiền thuế"].sum()),
        int(ncc["Tiền thuế"].sum())}
chua = {int(bk["Tiền chưa thuế"].sum()), int(ts["Tiền chưa thuế"].sum()),
        int(ncc["Tiền chưa thuế"].sum())}
print("Kiểm tra chéo 3 sheet: tiền chưa thuế "
      + ("khớp" if len(chua) == 1 else "LỆCH")
      + ", tiền thuế " + ("khớp" if len(thue) == 1 else "LỆCH"))
lech = int(bk["Tổng thanh toán"].sum() - bk["Tiền chưa thuế"].sum()
           - bk["Tiền thuế"].sum())
print(f"Tổng thanh toán - (chưa thuế + thuế) = {so_vn(lech)} đ")
print(f"Số dòng sheet Cần kiểm tra: {len(xem)} "
      f"(bằng số dòng 'Cần kiểm tra' ở Bảng kê: "
      f"{(bk['Trạng thái'] == 'Cần kiểm tra').sum()})")

tong_chua = int(bk["Tiền chưa thuế"].sum())
tong_thue = int(bk["Tiền thuế"].sum())

# 1) Biểu đồ cột: tiền chưa thuế theo nhà cung cấp (triệu đồng, làm tròn)
cot = [{"label": r["Nhà cung cấp"].replace("Công ty ", "").replace("TNHH ", "")
        .replace("CP ", ""), "value": round(r["Tiền chưa thuế"] / 1e6)}
       for _, r in ncc.head(5).iterrows()]
Path("cot_nha_cung_cap.json").write_text(json.dumps(cot, ensure_ascii=False))
print("Biểu đồ, tiền chưa thuế (triệu đồng):")
for c in cot:
    print(f"  {c['label']:<22} {c['value']}")
print(f"Sheet nhà cung cấp có {len(ncc)} dòng, "
      f"nhưng chỉ {ncc['Nhà cung cấp'].nunique()} tên khác nhau")

# 2) Bảng theo thuế suất (CSV)
with open("bang_theo_thue_suat.csv", "w", newline="") as f:
    ghi = csv.writer(f)
    ghi.writerow(["Thuế suất", "Số dòng", "Tiền chưa thuế", "Tiền thuế"])
    for _, r in ts.iterrows():
        ghi.writerow([r["Thuế suất"], r["Số dòng"],
                      so_vn(r["Tiền chưa thuế"]), so_vn(r["Tiền thuế"])])

# 3) Bảng các hóa đơn cần kiểm tra (CSV)
with open("bang_can_kiem_tra.csv", "w", newline="") as f:
    ghi = csv.writer(f)
    ghi.writerow(["Số HĐ", "Người bán", "Tổng thanh toán", "Ghi chú"])
    for _, r in xem.head(6).iterrows():
        ghi.writerow([r["Số HĐ"], r["Người bán"].replace("Công ty ", ""),
                      so_vn(r["Tổng thanh toán"]), r["Ghi chú"][:44]])

# 4) Trang tóm tắt HTML (bảng kết quả) để chụp hình
max_ncc = ncc["Tiền chưa thuế"].max()
hang_ncc = "".join(
    f"<tr><td>{r['Nhà cung cấp']}</td><td class=so>{r['Số HĐ']}</td>"
    f"<td class=so>{so_vn(r['Tiền chưa thuế'])}</td>"
    f"<td><div class=thanh style='width:"
    f"{r['Tiền chưa thuế'] / max_ncc * 150:.0f}px'></div></td></tr>"
    for _, r in ncc.iterrows())
hang_ts = "".join(
    f"<tr><td>{r['Thuế suất']}</td><td class=so>{r['Số dòng']}</td>"
    f"<td class=so>{so_vn(r['Tiền chưa thuế'])}</td>"
    f"<td class=so>{so_vn(r['Tiền thuế'])}</td></tr>"
    for _, r in ts.iterrows())
html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<style>
body {{ margin: 0; background: #F3F6F4; color: #18261F;
        font-family: "Helvetica Neue", Arial, sans-serif; }}
.khung {{ padding: 34px 44px; }}
h1 {{ font-size: 36px; margin: 0 0 6px; }}
.phu {{ font-size: 21px; color: #56665E; margin-bottom: 24px; }}
.so-lieu {{ display: flex; gap: 18px; margin-bottom: 24px; }}
.o {{ flex: 1; background: #fff; border-radius: 14px; padding: 16px 22px;
      border: 1px solid #DCE5E0; }}
.o b {{ display: block; font-size: 32px; color: #1E6B52; }}
.o span {{ font-size: 19px; color: #56665E; }}
.hai-cot {{ display: flex; gap: 22px; align-items: flex-start; }}
.the {{ flex: 1; background: #fff; border-radius: 14px; padding: 16px 22px;
        border: 1px solid #DCE5E0; }}
h2 {{ font-size: 23px; margin: 4px 0 10px; }}
table {{ border-collapse: collapse; font-size: 20px; width: 100%; }}
th, td {{ white-space: nowrap; }}
th {{ text-align: left; color: #56665E; font-weight: 600; padding: 7px 8px;
      border-bottom: 2px solid #DCE5E0; }}
td {{ padding: 8px 8px; border-bottom: 1px solid #EDF1EF; }}
.so {{ text-align: right; font-variant-numeric: tabular-nums; }}
.thanh {{ height: 16px; background: #2FA37A; border-radius: 4px; }}
</style></head><body><div class="khung">
<h1>Bảng kết quả: bảng kê hóa đơn đầu vào tháng 10/2026</h1>
<div class="phu">Gộp từ file XML hóa đơn · dữ liệu mẫu (giả lập)</div>
<div class="so-lieu">
<div class="o"><b>{len(bk)}</b><span>Hóa đơn duy nhất</span></div>
<div class="o"><b>{so_vn(tong_chua)} đ</b><span>Tiền chưa thuế</span></div>
<div class="o"><b>{so_vn(tong_thue)} đ</b><span>Tiền thuế</span></div>
<div class="o"><b>{len(xem)}</b><span>Cần kiểm tra</span></div>
</div>
<div class="hai-cot">
<div class="the"><h2>Theo nhà cung cấp (đ, chưa thuế)</h2><table>
<tr><th>Nhà cung cấp</th><th>Số HĐ</th><th>Chưa thuế</th><th></th></tr>
{hang_ncc}</table></div>
<div class="the"><h2>Theo thuế suất (đ)</h2><table>
<tr><th>Thuế suất</th><th>Dòng</th><th>Chưa thuế</th><th>Thuế</th></tr>
{hang_ts}</table></div>
</div></div></body></html>"""
Path("tom_tat.html").write_text(html)

# 5) Cây thư mục trước / sau khi chạy (cho hình minh họa)
cac_file = sorted(p.name for p in Path("du_lieu").glob("*.xml"))
truoc = ["bang-ke-hoa-don/", f"├── du_lieu/    {len(cac_file)} file .xml"]
truoc += [f"│   ├── {ten}" for ten in cac_file[:2]]
truoc += [f"│   └── … và {len(cac_file) - 2} file khác",
          "├── hoa_don.py    đọc, kiểm tra 1 file", "└── tong_hop.py   script chính"]
sau = ["bang-ke-hoa-don/", "├── du_lieu/    giữ nguyên, không sửa",
       "├── hoa_don.py", "├── tong_hop.py", "└── bang_ke_dau_vao.xlsx"]
for k, (ten, b) in enumerate(bao_cao.items()):
    nhanh = "└" if k == len(bao_cao) - 1 else "├"
    sau.append(f"    {nhanh}── {ten:<18} {so_vn(len(b))} dòng")
Path("cay_thu_muc.json").write_text(
    json.dumps({"before": truoc, "after": sau}, ensure_ascii=False, indent=1))

print("Đã xuất: cot_nha_cung_cap.json, bang_theo_thue_suat.csv,")
print("         bang_can_kiem_tra.csv, tom_tat.html, cay_thu_muc.json")
