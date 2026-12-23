"""Đọc lại file báo cáo vừa tạo để kiểm tra chéo, rồi xuất dữ liệu cho hình ảnh.

Mọi con số trên hình trong video đều lấy từ file bao_cao_thu_chi.xlsx thật.
"""
import csv
import json
from pathlib import Path

import pandas as pd

from ham_so_quy import so_vn

bao_cao = pd.read_excel("bao_cao_thu_chi.xlsx", sheet_name=None)
print(f"Đọc lại bao_cao_thu_chi.xlsx: {len(bao_cao)} sheet")
for ten, bang in bao_cao.items():
    print(f"  {ten}: {so_vn(len(bang))} dòng x {len(bang.columns)} cột")

thang = bao_cao["Tổng hợp tháng"]
thu_muc = bao_cao["Thu theo khoản mục"].set_index("Khoản mục")
chi_muc = bao_cao["Chi theo khoản mục"].set_index("Khoản mục")
chi_tiet = bao_cao["Chi tiết"]

thu_3 = {int(thang["Thu"].sum()), int(thu_muc.loc["Tổng", "Cộng"]),
         int(chi_tiet.loc[chi_tiet["Hướng"] == "thu", "Số tiền"].sum())}
chi_3 = {int(thang["Chi"].sum()), int(chi_muc.loc["Tổng", "Cộng"]),
         int(chi_tiet.loc[chi_tiet["Hướng"] == "chi", "Số tiền"].sum())}
noi_tiep = (thang["Tồn đầu"] + thang["Thu"] - thang["Chi"] == thang["Tồn cuối"]).all()
print("Kiểm tra chéo: tổng thu 3 nơi", "khớp" if len(thu_3) == 1 else "LỆCH",
      f"({so_vn(max(thu_3))} đ)")
print("Kiểm tra chéo: tổng chi 3 nơi", "khớp" if len(chi_3) == 1 else "LỆCH",
      f"({so_vn(max(chi_3))} đ)")
print("Tồn cuối = tồn đầu + thu - chi ở cả 6 tháng:",
      "đúng" if noi_tiep else "SAI")


def trieu(so):
    """152345000 -> '152,3' (triệu đồng, dấu phẩy thập phân kiểu Việt Nam)."""
    return f"{so / 1e6:.1f}".replace(".", ",")


# 1) Biểu đồ cột: chi theo khoản mục (triệu đồng), không tính nộp ngân hàng
chi_that = (chi_muc.drop(index=["Tổng", "Nộp tiền vào ngân hàng"])["Cộng"]
            .sort_values(ascending=False))
cot = [{"label": ten, "value": round(v / 1e6, 1)} for ten, v in chi_that.items()]
Path("cot_chi_muc.json").write_text(json.dumps(cot, ensure_ascii=False))
print("Chi theo khoản mục, không kể nộp ngân hàng (triệu đồng):")
for c in cot:
    print(f"  {c['label']:<24}{str(c['value']).replace('.', ','):>7}")

# 2) Bảng tổng hợp theo tháng (triệu đồng)
cac_cot = ["Tháng", "Tồn đầu", "Thu", "Chi", "Tồn cuối"]
with open("bang_tong_hop_thang.csv", "w", newline="") as f:
    ghi = csv.writer(f)
    ghi.writerow(cac_cot)
    for _, r in thang.iterrows():
        ghi.writerow([r["Tháng"]] + [trieu(r[c]) for c in cac_cot[1:]])

# 3) Bảng đối chiếu tồn cuối: tính lại so với sổ ghi
with open("bang_doi_chieu.csv", "w", newline="") as f:
    ghi = csv.writer(f)
    ghi.writerow(["Tháng", "Tồn cuối tính lại", "Tồn cuối theo sổ", "Chênh"])
    for _, r in thang.iterrows():
        chenh = int(r["Tồn cuối theo sổ"] - r["Tồn cuối"])
        ghi.writerow([r["Tháng"], so_vn(r["Tồn cuối"]), so_vn(r["Tồn cuối theo sổ"]),
                      f"{chenh:+,}".replace(",", ".") if chenh else "0"])

# 4) Bảng "sau khi làm sạch": các dòng đầu của sheet T03
t03 = chi_tiet[chi_tiet["Sheet"] == "T03"].head(6)
with open("bang_sau_lam_sach.csv", "w", newline="") as f:
    ghi = csv.writer(f)
    ghi.writerow(["Ngày", "Số phiếu", "Diễn giải", "Khoản mục", "Số tiền"])
    for _, r in t03.iterrows():
        dau = "+" if r["Hướng"] == "thu" else "-"
        ghi.writerow([pd.Timestamp(r["Ngày"]).strftime("%d/%m/%Y"), r["Số phiếu"],
                      r["Diễn giải"], r["Khoản mục"], dau + so_vn(r["Số tiền"])])

# 5) Trang tóm tắt HTML (bảng kết quả) để chụp hình
tong_thu, tong_chi = max(thu_3), max(chi_3)
ton_cuoi = int(thang["Tồn cuối"].iloc[-1])
hang_thang = "".join(
    "<tr>" + f"<td>{r['Tháng']}</td>"
    + "".join(f"<td class=so>{trieu(r[c])}</td>" for c in cac_cot[1:])
    + "</tr>" for _, r in thang.iterrows())
lon_nhat = chi_that.max()
hang_muc = "".join(
    f"<tr><td>{ten}</td><td class=so>{trieu(v)}</td><td><div class=thanh "
    f"style='width:{v / lon_nhat * 150:.0f}px'></div></td></tr>"
    for ten, v in chi_that.items())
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
<h1>Bảng kết quả: thu chi tiền mặt 6 tháng đầu năm 2026</h1>
<div class="phu">Lập tự động từ sổ quỹ 6 sheet · dữ liệu mẫu (giả lập)</div>
<div class="so-lieu">
<div class="o"><b>{so_vn(tong_thu)} đ</b><span>Tổng thu</span></div>
<div class="o"><b>{so_vn(tong_chi)} đ</b><span>Tổng chi</span></div>
<div class="o"><b>{so_vn(ton_cuoi)} đ</b><span>Tồn cuối tháng 6</span></div>
<div class="o"><b>{so_vn(len(chi_tiet))}</b><span>Dòng giao dịch</span></div>
</div>
<div class="hai-cot">
<div class="the"><h2>Theo tháng (triệu đồng)</h2><table>
<tr>{"".join(f"<th>{c}</th>" for c in cac_cot)}</tr>{hang_thang}</table></div>
<div class="the"><h2>Chi theo khoản mục (triệu đồng)</h2><table>
<tr><th>Khoản mục</th><th>Chi</th><th></th></tr>{hang_muc}</table></div>
</div></div></body></html>"""
Path("tom_tat.html").write_text(html)

# 6) Cây thư mục trước / sau khi chạy (cho hình minh họa)
truoc = ["thu-chi/", "├── so_quy_2026.xlsx   6 sheet tháng + 2 sheet phụ",
         "├── ham_so_quy.py      các hàm đọc ô, phân loại",
         "└── lap_bang.py        script chính"]
sau = ["thu-chi/", "├── so_quy_2026.xlsx   giữ nguyên, không sửa",
       "├── ham_so_quy.py", "├── lap_bang.py",
       "└── bao_cao_thu_chi.xlsx"]
for k, (ten, bang) in enumerate(bao_cao.items()):
    nhanh = "└" if k == len(bao_cao) - 1 else "├"
    sau.append(f"    {nhanh}── {ten:<19} {so_vn(len(bang))} dòng")
Path("cay_thu_muc.json").write_text(
    json.dumps({"before": truoc, "after": sau}, ensure_ascii=False, indent=1))

print("Đã xuất: cot_chi_muc.json, bang_tong_hop_thang.csv, bang_doi_chieu.csv,")
print("         bang_sau_lam_sach.csv, tom_tat.html, cay_thu_muc.json")
