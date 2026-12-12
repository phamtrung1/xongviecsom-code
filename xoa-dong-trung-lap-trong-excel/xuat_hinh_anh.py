"""Đọc lại file kết quả để kiểm tra chéo, rồi xuất dữ liệu cho hình ảnh.

Mọi con số trên hình trong video đều lấy từ file danh_ba_sach.xlsx thật.
"""
import csv
import json
from pathlib import Path

import pandas as pd

from chuan_hoa import khoa_o

goc = pd.read_excel("danh_ba_khach_hang.xlsx", dtype=str)
kq = pd.read_excel("danh_ba_sach.xlsx", sheet_name=None)
sach, xoa, xem = kq["Danh bạ sạch"], kq["Đã xóa"], kq["Cần xem lại"]
print(f"Đọc lại danh_ba_sach.xlsx: {len(kq)} sheet")
for ten, b in kq.items():
    print(f"  {ten}: {len(b)} dòng x {len(b.columns)} cột")

# Kiểm tra chéo: dòng sạch + dòng đã xóa phải đúng bằng số dòng file gốc
du = len(sach) + len(xoa)
chong = set(sach["Dòng Excel"]) & set(xoa["Dòng Excel"])
print(f"Kiểm tra chéo: {len(sach)} + {len(xoa)} = {du}, file gốc {len(goc)} dòng"
      f" -> {'khớp' if du == len(goc) and not chong else 'LỆCH'}")
khoa = (sach["Họ tên"].map(lambda s: khoa_o("Họ tên", s, 4)) + "|"
        + sach["SĐT"].fillna("").map(lambda s: khoa_o("SĐT", s, 4)))
con_trung = khoa[~khoa.str.endswith("|")].duplicated(keep=False).sum()
print(f"Bảng sạch còn {con_trung} dòng cùng tên + SĐT (cặp email khác nhau)")


def hien(chu):
    """Cho thấy ký tự vô hình: dấu cách đầu cuối, NBSP, tab."""
    chu = str(chu).replace(" ", "[NBSP]").replace("\t", "[tab]")
    return f'"{chu}"'


# 1) Biểu đồ cột: số dòng đã xóa theo lý do
dem = xoa["Lý do"].value_counts()
cot = [{"label": k, "value": int(v)} for k, v in dem.items()]
Path("cot_ly_do.json").write_text(json.dumps(cot, ensure_ascii=False))
print("Số dòng đã xóa theo lý do (dữ liệu cho biểu đồ):")
for c in cot:
    print(f"  {c['label']:<22}{c['value']:>3}")

# 2) Bảng: mỗi lý do lấy một dòng đã xóa làm ví dụ
vi_du = xoa.groupby("Lý do", sort=False).head(1)
with open("bang_dong_da_xoa.csv", "w", newline="") as f:
    ghi = csv.writer(f)
    ghi.writerow(["Dòng", "Họ tên (gốc)", "SĐT (gốc)", "Lý do", "Giữ dòng"])
    for _, r in vi_du.iterrows():
        ghi.writerow([r["Dòng Excel"], hien(r["Họ tên"]), r["SĐT"],
                      r["Lý do"], r["Giữ lại dòng"]])

# 3) Bảng: các cặp nghi trùng, mỗi kiểu gợi ý lấy một cặp
mau = xem.groupby("Gợi ý", sort=False).head(1)
with open("bang_can_xem.csv", "w", newline="") as f:
    ghi = csv.writer(f)
    ghi.writerow(["Dòng A", "Dòng B", "Họ tên A", "Họ tên B", "SĐT A",
                  "SĐT B", "Gợi ý"])
    for _, r in mau.iterrows():
        ghi.writerow([r["Dòng A"], r["Dòng B"], r["Họ tên A"], r["Họ tên B"],
                      r["SĐT A"], r["SĐT B"], r["Gợi ý"]])

# 4) Trang tóm tắt HTML (bảng kết quả) để chụp hình
toi_da = max(dem)
hang_ly_do = "".join(
    f"<tr><td>{k}</td><td class=so>{v}</td><td><div class=thanh "
    f"style='width:{v / toi_da * 190:.0f}px'></div></td></tr>"
    for k, v in dem.items())
hang_goi_y = "".join(
    f"<tr><td>{k}</td><td class=so>{v}</td></tr>"
    for k, v in xem["Gợi ý"].value_counts().items())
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
.o b {{ display: block; font-size: 34px; color: #1E6B52; }}
.o span {{ font-size: 19px; color: #56665E; }}
.hai-cot {{ display: flex; gap: 22px; align-items: flex-start; }}
.the {{ flex: 1; background: #fff; border-radius: 14px; padding: 16px 22px;
        border: 1px solid #DCE5E0; }}
h2 {{ font-size: 23px; margin: 4px 0 10px; }}
table {{ border-collapse: collapse; font-size: 21px; width: 100%; }}
td {{ padding: 8px 8px; border-bottom: 1px solid #EDF1EF; }}
.so {{ text-align: right; font-variant-numeric: tabular-nums; }}
.thanh {{ height: 16px; background: #2FA37A; border-radius: 4px; }}
</style></head><body><div class="khung">
<h1>Bảng kết quả: làm sạch danh bạ khách hàng</h1>
<div class="phu">Dữ liệu mẫu (giả lập) · đọc lại từ danh_ba_sach.xlsx</div>
<div class="so-lieu">
<div class="o"><b>{len(goc)}</b><span>Dòng trong file gốc</span></div>
<div class="o"><b>{len(xoa)}</b><span>Dòng trùng đã xóa</span></div>
<div class="o"><b>{len(sach)}</b><span>Dòng còn lại</span></div>
<div class="o"><b>{len(xem)}</b><span>Cặp cần người xem</span></div>
</div>
<div class="hai-cot">
<div class="the"><h2>Đã xóa, theo lý do</h2><table>{hang_ly_do}</table></div>
<div class="the"><h2>Cần xem lại, theo gợi ý</h2><table>{hang_goi_y}</table></div>
</div></div></body></html>"""
Path("tom_tat.html").write_text(html)

# 5) Cây thư mục trước / sau khi chạy
truoc = ["xoa-trung/", "├── danh_ba_khach_hang.xlsx", "├── chuan_hoa.py",
         "└── xoa_trung.py"]
sau = ["xoa-trung/", "├── danh_ba_khach_hang.xlsx   giữ nguyên, không sửa",
       "├── chuan_hoa.py", "├── xoa_trung.py", "└── danh_ba_sach.xlsx"]
for k, (ten, b) in enumerate(kq.items()):
    nhanh = "└" if k == len(kq) - 1 else "├"
    sau.append(f"    {nhanh}── {ten:<13} {len(b)} dòng")
Path("cay_thu_muc.json").write_text(
    json.dumps({"before": truoc, "after": sau}, ensure_ascii=False, indent=1))

print("Đã xuất: cot_ly_do.json, bang_dong_da_xoa.csv, bang_can_xem.csv,")
print("         tom_tat.html, cay_thu_muc.json")
