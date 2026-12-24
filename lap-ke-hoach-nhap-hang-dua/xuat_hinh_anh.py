"""Đọc lại file kế hoạch vừa tạo để kiểm tra chéo, rồi xuất dữ liệu cho hình.

Mọi con số trên hình trong video đều đọc từ file ke_hoach_nhap_hang.xlsx.
"""
import csv
import json
from pathlib import Path

import pandas as pd

from ke_hoach import so_vn, thap_phan

file_xlsx = pd.read_excel("ke_hoach_nhap_hang.xlsx", sheet_name=None)
print(f"Đọc lại ke_hoach_nhap_hang.xlsx: {len(file_xlsx)} sheet")
for ten, bang in file_xlsx.items():
    print(f"  {ten}: {len(bang)} dòng x {len(bang.columns)} cột")

can_dat = file_xlsx["Cần đặt ngay"]
tat_ca = file_xlsx["Tất cả sản phẩm"]
tien_1 = int(can_dat["Tiền nhập"].sum())
tien_2 = int(tat_ca["Tiền nhập"].sum())
sl_1 = int(can_dat["SL cần đặt"].sum())
sl_2 = int(tat_ca["SL cần đặt"].sum())
khop = tien_1 == tien_2 and sl_1 == sl_2
print(f"Kiểm tra chéo: 2 sheet cùng ra {so_vn(tien_1)} đ, {sl_1} cái -> "
      f"{'khớp' if khop else 'LỆCH, cần kiểm tra'}")
# mỗi dòng: tiền nhập phải bằng số lượng nhân giá vốn
sai = tat_ca[tat_ca["SL cần đặt"] * tat_ca["Giá vốn"] != tat_ca["Tiền nhập"]]
print(f"Dòng có tiền nhập sai: {len(sai)}")

# 1) Biểu đồ cột: số ngày còn bán của từng sản phẩm
cot = [{"label": r["Sản phẩm"], "value": round(r["Còn bán (ngày)"])}
       for _, r in tat_ca.iterrows()]
Path("cot_con_ban.json").write_text(json.dumps(cot, ensure_ascii=False),
                                    encoding="utf-8")
print("Còn bán (ngày): " + " ".join(
    f"{r['Mã SP'][-2:]}:{c['value']}" for (_, r), c in
    zip(tat_ca.iterrows(), cot)))

# 2) Bảng "cần đặt ngay" (sheet 1)
cac_cot = ["Mã SP", "Sản phẩm", "Bán/ngày", "Còn bán (ngày)", "SL cần đặt",
           "Tiền nhập"]
with open("bang_can_dat.csv", "w", newline="", encoding="utf-8") as f:
    ghi = csv.writer(f)
    ghi.writerow(["Mã SP", "Sản phẩm", "Bán/ngày", "Còn bán", "Cần đặt",
                  "Tiền nhập (đ)"])
    for _, r in can_dat.iterrows():
        ghi.writerow([r["Mã SP"], r["Sản phẩm"], thap_phan(r["Bán/ngày"]),
                      thap_phan(r["Còn bán (ngày)"]), r["SL cần đặt"],
                      so_vn(r["Tiền nhập"])])

# 3) Bảng toàn bộ sản phẩm (cột chính)
with open("bang_tat_ca.csv", "w", newline="", encoding="utf-8") as f:
    ghi = csv.writer(f)
    ghi.writerow(["Mã SP", "Sản phẩm", "Còn bán", "Giao hàng",
                  "Đặt muộn nhất", "Trạng thái"])
    for _, r in tat_ca.iterrows():
        ghi.writerow([r["Mã SP"], r["Sản phẩm"],
                      thap_phan(r["Còn bán (ngày)"]),
                      f"{r['Giao hàng (ngày)']} ngày",
                      pd.Timestamp(r["Đặt muộn nhất"]).strftime("%d/%m/%Y"),
                      r["Trạng thái"]])

# 4) Trang tóm tắt HTML (bảng kết quả) để chụp hình
MAU = {"Đặt ngay": "#F8D7D3", "Sắp tới hạn": "#FCEFC7", "Tồn nhiều": "#DCE6F5",
       "Ổn": "#E4F2EA"}
dem = tat_ca["Trạng thái"].value_counts()
hang = "".join(
    f"<tr><td>{r['Mã SP']}</td><td>{r['Sản phẩm']}</td>"
    f"<td class=so>{thap_phan(r['Còn bán (ngày)'])}</td>"
    f"<td class=so>{r['Giao hàng (ngày)']}</td>"
    f"<td style='background:{MAU[r['Trạng thái']]}'>{r['Trạng thái']}</td>"
    f"<td class=so>{r['SL cần đặt'] or ''}</td></tr>"
    for _, r in tat_ca.iterrows())
html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<style>
body {{ margin: 0; background: #F3F6F4; color: #18261F;
        font-family: "Helvetica Neue", Arial, sans-serif; }}
.khung {{ padding: 30px 44px; }}
h1 {{ font-size: 34px; margin: 0 0 6px; }}
.phu {{ font-size: 20px; color: #56665E; margin-bottom: 18px; }}
.so-lieu {{ display: flex; gap: 18px; margin-bottom: 18px; }}
.o {{ flex: 1; background: #fff; border-radius: 14px; padding: 14px 22px;
      border: 1px solid #DCE5E0; }}
.o b {{ display: block; font-size: 32px; color: #1E6B52; }}
.o span {{ font-size: 18px; color: #56665E; }}
table {{ border-collapse: collapse; font-size: 19px; width: 100%;
         background: #fff; }}
th {{ text-align: left; color: #56665E; padding: 6px 10px;
      border-bottom: 2px solid #DCE5E0; }}
td {{ padding: 5px 10px; border-bottom: 1px solid #EDF1EF; }}
.so {{ text-align: right; font-variant-numeric: tabular-nums; }}
</style></head><body><div class="khung">
<h1>Bảng kết quả: kế hoạch nhập hàng ngày 14/12/2026</h1>
<div class="phu">12 sản phẩm, tính từ 28 ngày bán gần nhất
· dữ liệu mẫu (giả lập)</div>
<div class="so-lieu">
<div class="o"><b>{dem.get('Đặt ngay', 0)}</b><span>Mặt hàng cần đặt ngay</span></div>
<div class="o"><b>{dem.get('Sắp tới hạn', 0)}</b><span>Sắp tới hạn</span></div>
<div class="o"><b>{sl_1}</b><span>Tổng số cái cần đặt</span></div>
<div class="o"><b>{so_vn(tien_1)} đ</b><span>Tiền nhập dự kiến</span></div>
</div>
<table><tr><th>Mã</th><th>Sản phẩm</th><th>Còn bán (ngày)</th>
<th>Giao (ngày)</th><th>Trạng thái</th><th>Cần đặt</th></tr>{hang}</table>
</div></body></html>"""
Path("tom_tat.html").write_text(html, encoding="utf-8")

# 5) Cây thư mục trước / sau khi chạy
truoc = ["nhap-hang/", "├── don_hang.csv     đơn hàng 120 ngày",
         "├── san_pham.csv     tồn kho, ngày giao, lô",
         "├── het_hang.csv     các ngày hết hàng",
         "├── quy_dinh.py      ngày dự phòng, ngày chốt",
         "├── ke_hoach.py      các hàm tính",
         "└── lap_ke_hoach.py  script chính"]
sau = ["nhap-hang/", "├── don_hang.csv     giữ nguyên",
       "├── san_pham.csv     giữ nguyên", "├── …", "└── ke_hoach_nhap_hang.xlsx"]
for k, (ten, bang) in enumerate(file_xlsx.items()):
    nhanh = "└" if k == len(file_xlsx) - 1 else "├"
    sau.append(f"    {nhanh}── {ten:<17} {len(bang)} dòng")
Path("cay_thu_muc.json").write_text(
    json.dumps({"before": truoc, "after": sau}, ensure_ascii=False, indent=1),
    encoding="utf-8")

print("Đã xuất: cot_con_ban.json, bang_can_dat.csv, bang_tat_ca.csv,")
print("         tom_tat.html, cay_thu_muc.json")
