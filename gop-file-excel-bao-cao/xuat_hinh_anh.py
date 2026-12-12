"""Đọc lại file báo cáo vừa tạo để kiểm tra, rồi xuất dữ liệu cho hình ảnh.

Mọi con số trên hình trong video đều lấy từ file bao_cao_tong_hop.xlsx thật.
"""
import csv
import json
from pathlib import Path

import pandas as pd

from lam_sach import so_vn, tim_dong_tieu_de, TEN_COT, khoa

bao_cao = pd.read_excel("bao_cao_tong_hop.xlsx", sheet_name=None)
print(f"Đọc lại bao_cao_tong_hop.xlsx: {len(bao_cao)} sheet")
for ten, bang in bao_cao.items():
    print(f"  {ten}: {so_vn(len(bang))} dòng x {len(bang.columns)} cột")

cn = bao_cao["Theo chi nhánh"]
thang = bao_cao["Theo tháng"]
du_lieu = bao_cao["Dữ liệu sạch"]
tong = {int(cn["Doanh thu"].sum()), int(thang["Tổng"].sum()),
        int(du_lieu["Doanh thu"].sum())}
ket_qua = "khớp" if len(tong) == 1 else "LỆCH, cần kiểm tra"
print(f"Kiểm tra chéo: tổng của 3 sheet là {so_vn(max(tong))} đ -> {ket_qua}")


def trieu(so):
    """152345000 -> '152,3' (triệu đồng, dấu phẩy thập phân kiểu Việt Nam)."""
    return f"{so / 1e6:.1f}".replace(".", ",")


# 1) Biểu đồ cột: doanh thu theo chi nhánh (triệu đồng, làm tròn)
cot = [{"label": r["Chi nhánh"], "value": round(r["Doanh thu"] / 1e6)}
       for _, r in cn.iterrows()]
Path("cot_chi_nhanh.json").write_text(json.dumps(cot, ensure_ascii=False))
print("Biểu đồ (triệu đồng): "
      + " | ".join(f"{c['label']} {c['value']}" for c in cot))

# 2) Bảng theo tháng, đơn vị triệu đồng
print("Doanh thu theo tháng (triệu đồng):")
cac_cot = list(thang.columns)
print("  " + "".join(f"{c:>9}" for c in cac_cot))
with open("bang_theo_thang.csv", "w", newline="") as f:
    ghi = csv.writer(f)
    ghi.writerow(cac_cot)
    for _, r in thang.iterrows():
        dong = [r["Tháng"]] + [trieu(r[c]) for c in cac_cot[1:]]
        ghi.writerow(dong)
        print("  " + "".join(f"{o:>9}" for o in dong))

# 3) Bảng "sau khi làm sạch": đúng những dòng đầu của file CT tháng 2
tho = pd.read_excel("du_lieu/CT_doanhthu_T2.xlsx", header=None)
i = tim_dong_tieu_de(tho)
cot_ma = [TEN_COT.get(khoa(o)) for o in tho.iloc[i]].index("ma_don")
cac_ma = list(tho.iloc[i + 1:, cot_ma].dropna()[:4])
sach = du_lieu.set_index("Mã đơn").loc[cac_ma].reset_index()
with open("bang_sau_lam_sach.csv", "w", newline="") as f:
    ghi = csv.writer(f)
    ghi.writerow(["Ngày", "Mã đơn", "Chi nhánh", "Sản phẩm", "SL",
                  "Doanh thu"])
    for _, r in sach.iterrows():
        ghi.writerow([r["Ngày"].strftime("%d/%m/%Y"), r["Mã đơn"],
                      r["Chi nhánh"], r["Sản phẩm"], r["Số lượng"],
                      so_vn(r["Doanh thu"])])

# 4) Trang tóm tắt HTML (bảng kết quả) để chụp hình
so_file = du_lieu["File gốc"].nunique()
max_cn = cn["Doanh thu"].max()


def dong_chi_nhanh(r):
    rong = r["Doanh thu"] / max_cn * 150          # độ dài thanh ngang (px)
    ty_trong = f"{r['Tỷ trọng'] * 100:.1f}".replace(".", ",")
    return (f"<tr><td>{r['Chi nhánh']}</td><td class=so>{r['Số đơn']}</td>"
            f"<td class=so>{so_vn(r['Doanh thu'])}</td>"
            f"<td><div class=thanh style='width:{rong:.0f}px'></div></td>"
            f"<td class=so>{ty_trong}%</td></tr>")


hang_cn = "".join(dong_chi_nhanh(r) for _, r in cn.iterrows())
hang_thang = "".join(
    "<tr>" + f"<td>{r['Tháng']}</td>"
    + "".join(f"<td class=so>{trieu(r[c])}</td>" for c in cac_cot[1:])
    + "</tr>" for _, r in thang.iterrows())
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
th, td {{ white-space: nowrap; }}
th {{ text-align: left; color: #56665E; font-weight: 600; padding: 7px 8px;
      border-bottom: 2px solid #DCE5E0; }}
td {{ padding: 8px 8px; border-bottom: 1px solid #EDF1EF; }}
.so {{ text-align: right; font-variant-numeric: tabular-nums; }}
.thanh {{ height: 16px; background: #2FA37A; border-radius: 4px; }}
</style></head><body><div class="khung">
<h1>Bảng kết quả: doanh thu 6 tháng đầu năm 2026</h1>
<div class="phu">Gộp tự động từ {so_file} file Excel của {len(cn)} chi nhánh
· dữ liệu mẫu (giả lập)</div>
<div class="so-lieu">
<div class="o"><b>{so_vn(max(tong))} đ</b><span>Tổng doanh thu</span></div>
<div class="o"><b>{so_vn(len(du_lieu))}</b>
<span>Đơn hàng sau làm sạch</span></div>
<div class="o"><b>{so_file}</b><span>File đã gộp</span></div>
<div class="o"><b>{len(cn)}</b><span>Chi nhánh</span></div>
</div>
<div class="hai-cot">
<div class="the"><h2>Theo chi nhánh</h2><table>
<tr><th>Chi nhánh</th><th>Số đơn</th><th>Doanh thu (đ)</th><th></th>
<th>Tỷ trọng</th></tr>{hang_cn}</table></div>
<div class="the"><h2>Theo tháng (triệu đồng)</h2><table>
<tr>{"".join(f"<th>{c}</th>" for c in cac_cot)}</tr>{hang_thang}</table></div>
</div></div></body></html>"""
Path("tom_tat.html").write_text(html)

# 5) Cây thư mục trước / sau khi chạy (cho hình minh họa)
cac_file = sorted(p.name for p in Path("du_lieu").glob("*.xlsx"))
mot_file_moi_cn = cac_file[::6]
truoc = ["gop-bao-cao/", f"├── du_lieu/          {len(cac_file)} file .xlsx"]
truoc += [f"│   ├── {ten}" for ten in mot_file_moi_cn]
truoc += [f"│   └── … và {len(cac_file) - len(mot_file_moi_cn)} file khác",
          "├── lam_sach.py       các hàm làm sạch",
          "└── gop_bao_cao.py    script chính"]
sau = ["gop-bao-cao/", "├── du_lieu/          giữ nguyên, không sửa",
       "├── lam_sach.py", "├── gop_bao_cao.py",
       "└── bao_cao_tong_hop.xlsx"]
for k, (ten, bang) in enumerate(bao_cao.items()):
    nhanh = "└" if k == len(bao_cao) - 1 else "├"
    sau.append(f"    {nhanh}── {ten:<15} {so_vn(len(bang))} dòng")
Path("cay_thu_muc.json").write_text(
    json.dumps({"before": truoc, "after": sau}, ensure_ascii=False, indent=1))

print("Đã xuất: cot_chi_nhanh.json, bang_theo_thang.csv,")
print("         bang_sau_lam_sach.csv, tom_tat.html, cay_thu_muc.json")
