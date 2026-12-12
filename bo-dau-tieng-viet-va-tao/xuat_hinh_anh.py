"""Đối chiếu mã với đáp án, rồi xuất dữ liệu cho hình ảnh trong video."""
import csv
import json
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd
from html import escape as html_esc

dap_an = json.loads(Path("dap_an.json").read_text())
t1 = pd.read_excel("ma_khach_hang_T01.xlsx", dtype=object)
t2 = pd.read_excel("ma_khach_hang_T02.xlsx", dtype=object)
so = list(csv.DictReader(open("so_ma_khach_hang.csv", encoding="utf-8")))

# 1) Đối chiếu: mỗi mã chỉ thuộc về một khách thật?
ma_ve_khach = defaultdict(set)
khach_ve_ma = defaultdict(set)
for bang, pids in ((t1, dap_an["T01"]), (t2, dap_an["T02"])):
    for ma, pid in zip(bang["Mã khách hàng"], pids):
        ma_ve_khach[ma].add(pid)
        khach_ve_ma[pid].add(ma)
mot_ma_hai_khach = sum(len(v) > 1 for v in ma_ve_khach.values())
mot_khach_hai_ma = sorted(p for p, v in khach_ve_ma.items() if len(v) > 1)
print(f"Đáp án: {len(khach_ve_ma)} khách thật, sổ mã có {len(so)} mã")
print(f"Mã bị dùng chung cho 2 khách khác nhau: {mot_ma_hai_khach}")
print(f"Khách bị cấp 2 mã: {len(mot_khach_hai_ma)}"
      f" (đúng {len(dap_an['doi_sdt'])} khách đã đổi SĐT:"
      f" {'khớp' if mot_khach_hai_ma == sorted(dap_an['doi_sdt']) else 'LỆCH'})")
print("  " + ", ".join(dap_an["ten"][p] for p in mot_khach_hai_ma))

# 2) Biểu đồ cột: các tiền tố có nhiều khách nhất
dem = Counter(r["ma"].split("-")[1] for r in so).most_common(6)
cot = [{"label": t, "value": n} for t, n in dem]
Path("cot_tien_to.json").write_text(json.dumps(cot, ensure_ascii=False))
print("Tiền tố nhiều khách nhất: "
      + " | ".join(f"{c['label']} {c['value']}" for c in cot))

# 3) Bảng: cùng một khách, nhiều cách gõ, vẫn một mã
cac_dong = defaultdict(list)
for i, pid in enumerate(dap_an["T01"]):
    cac_dong[pid].append(i)
chon = []
for pid, ds in cac_dong.items():
    if len(ds) >= 2 and all(unicodedata.is_normalized("NFC", t1.iloc[i]["Họ tên"])
                            for i in ds):
        chon.append(ds)
    if len(chon) == 3:
        break
with open("bang_cung_mot_khach.csv", "w", newline="", encoding="utf-8") as f:
    ghi = csv.writer(f)
    ghi.writerow(["Họ tên trong file", "SĐT trong file", "Tên không dấu",
                  "Mã khách hàng"])
    for ds in chon:
        for i in ds[:2]:
            r = t1.iloc[i]
            ghi.writerow([r["Họ tên"], r["Số điện thoại"], r["Tên không dấu"],
                          r["Mã khách hàng"]])
print(f"Đã chọn {len(chon)} khách có từ 2 dòng nhập để làm bảng minh họa.")

# 4) Trang tóm tắt HTML (bảng kết quả) để chụp hình
tong_dong = len(t1) + len(t2)
hang = "".join(
    f"<tr><td><b>{r['Mã khách hàng']}</b></td><td>{html_esc(r['Họ tên'])}</td>"
    f"<td>{r['Tên không dấu']}</td><td>{r['SĐT chuẩn']}</td></tr>"
    for _, r in t1.head(6).iterrows())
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
.the {{ background: #fff; border-radius: 14px; padding: 16px 22px;
        border: 1px solid #DCE5E0; }}
h2 {{ font-size: 23px; margin: 4px 0 10px; }}
table {{ border-collapse: collapse; font-size: 21px; width: 100%; }}
th {{ text-align: left; color: #56665E; padding: 7px 8px;
      border-bottom: 2px solid #DCE5E0; }}
td {{ padding: 8px 8px; border-bottom: 1px solid #EDF1EF; }}
.so {{ text-align: right; width: 90px; }}
.thanh {{ height: 16px; background: #2FA37A; border-radius: 4px; }}
</style></head><body><div class="khung">
<h1>Bảng kết quả: mã khách hàng không trùng</h1>
<div class="phu">2 file khách hàng · dữ liệu mẫu (giả lập)</div>
<div class="so-lieu">
<div class="o"><b>{tong_dong}</b><span>Dòng đã đọc</span></div>
<div class="o"><b>{len(so)}</b><span>Mã trong sổ</span></div>
<div class="o"><b>{mot_ma_hai_khach}</b><span>Mã dùng chung</span></div>
</div>
<div class="the"><h2>6 dòng đầu của ma_khach_hang_T01.xlsx</h2><table>
<tr><th>Mã khách hàng</th><th>Họ tên (gốc)</th><th>Tên không dấu</th>
<th>SĐT chuẩn</th></tr>{hang}</table></div>
</div></body></html>"""
Path("tom_tat.html").write_text(html, encoding="utf-8")

# 5) Cây thư mục trước / sau
truoc = ["bo-dau-ma-khach/", "├── du_lieu/", "│   ├── khach_hang_T01.xlsx",
         "│   └── khach_hang_T02.xlsx", "├── lam_sach.py",
         "└── tao_ma_khach_hang.py"]
sau = ["bo-dau-ma-khach/", "├── du_lieu/          giữ nguyên, không sửa",
       "├── lam_sach.py", "├── tao_ma_khach_hang.py",
       "├── so_ma_khach_hang.csv",
       f"│   └── {len(so)} khách, mỗi khách một mã",
       "├── ma_khach_hang_T01.xlsx", "└── ma_khach_hang_T02.xlsx"]
Path("cay_thu_muc.json").write_text(
    json.dumps({"before": truoc, "after": sau}, ensure_ascii=False, indent=1))
print("Đã xuất: cot_tien_to.json, bang_cung_mot_khach.csv,")
print("         tom_tat.html, cay_thu_muc.json")
